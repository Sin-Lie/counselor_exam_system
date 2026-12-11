# -*- coding: utf-8 -*-
"""日常练习、模拟练习与收藏。"""

import math
import random
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.db import models, transaction
from django.http import FileResponse
from django.utils import timezone

from apps.exam.models import ExamQuestion
from apps.exam.services import (
    IMAGE_EXT_PATTERN,
    OBJECTIVE_TYPES,
    _build_essay_reference_answer,
    _generate_dynamic_options,
    _judge_objective_answer,
    _resolve_generated_question_type,
    _validate_answer_format,
)
from apps.system.models import QuestionTemplate, Student

from .models import PracticeFavorite, PracticeProgress, PracticeSession


SESSION_TTL = timedelta(hours=4)
EXPIRED = (4034, '练习会话已过期或已在其他页面更新，请重新载入练习')


def _owned_session(user_id, session_id=None, lock=False):
    records = PracticeSession.objects.select_for_update() if lock else PracticeSession.objects
    record = records.filter(user_id=user_id).first()
    if record and record.expires_at and record.expires_at > timezone.now():
        if session_id is None or session_id == record.session_id:
            return record
    return None


def _save(record, renew_id=False):
    if renew_id:
        record.session_id = f'prac_{uuid4().hex}'
    record.expires_at = timezone.now() + SESSION_TTL
    record.save(update_fields=['session_id', 'expires_at', 'data'])


def _question_snapshot(student, template, students):
    question_type = _resolve_generated_question_type(template)
    options, answer = _generate_dynamic_options(template, student, students)
    reference = {}
    if question_type == 'essay':
        options = None
        reference = _build_essay_reference_answer(ExamQuestion(student=student))
    elif question_type in OBJECTIVE_TYPES and (
        not options or not answer or sum(bool(value) for value in options.values()) < 2
    ):
        return None
    return {
        'question_id': template.id,
        'template_id': template.id,
        'title': template.stem.replace('{name}', student.name),
        'question_type': question_type,
        'options': options or {},
        'correct_answer': answer or '',
        'reference_answer': reference,
        'analysis': template.explanation or '',
    }


def _make_group(student, templates, students):
    return [item for template in templates
            if (item := _question_snapshot(student, template, students)) is not None]


def _fill_group(state, student, questions):
    state.update(
        student_xid=student.id, student_name=student.name, questions=questions, results={},
    )


def _summary(state):
    results = list(state.get('results', {}).values())
    return {
        'total': len(state['questions']),
        'answered': sum(bool(result['user_answer']) for result in results),
        'correct': sum(result['is_correct'] is True for result in results),
        'incorrect': sum(result['is_correct'] is False and bool(result['user_answer']) for result in results),
        'reviewed': sum(result['is_correct'] is None and bool(result['user_answer']) for result in results),
    }


def _public_session(record):
    state = record.data
    favorites = dict(PracticeFavorite.objects.filter(
        user_id=record.user_id,
        student_id=state['student_xid'],
        template_id__in=[q['question_id'] for q in state['questions']],
    ).values_list('template_id', 'id'))
    questions = []
    for question in state['questions']:
        public = {key: question[key] for key in (
            'question_id', 'template_id', 'title', 'question_type', 'options',
        )}
        public['favorite_id'] = favorites.get(question['question_id'])
        questions.append(public)
    return {
        'session_id': record.session_id,
        'mode': state['mode'],
        'feedback': state['feedback'],
        'student_xid': state['student_xid'],
        'student_name': state['student_name'],
        'questions': questions,
        'results': state['results'],
        'current_index': state['current_index'],
        'total_count': len(state['student_ids']),
        'group_finished': state['group_finished'],
        'is_finished': state['is_finished'],
        'summary': _summary(state),
        'previous_summaries': state['previous_summaries'],
        'progress': _calc_progress(record.user_id),
    }


def _calc_progress(user_id):
    return get_practice_result(user_id, '')[1]['progress']


def _random_group(user_id, students, templates, exclude=None):
    passed = set(PracticeProgress.objects.filter(
        user_id=user_id, student__advisor_id=user_id, is_passed=True,
    ).values_list('student_id', 'template_id'))
    others = [student for student in students if student.id != exclude]
    random.shuffle(others)
    current = [student for student in students if student.id == exclude]
    for student in others + current:
        pending = [template for template in templates if (student.id, template.id) not in passed]
        questions = _make_group(student, pending, students)
        if questions:
            return student, questions
    return None


def _start_group(record, mode, feedback, count):
    students = list(Student.objects.filter(advisor_id=record.user_id))
    if not students:
        return False, (400, '您名下暂无学生，请联系管理员导入或分配学生')
    templates = list(QuestionTemplate.objects.filter(is_active=True).order_by('id'))
    if not templates:
        return False, (400, '题库暂无启用的题目，请联系管理员添加')
    state = {
        'mode': mode, 'feedback': feedback, 'current_index': 0, 'student_ids': [],
        'is_finished': False, 'group_finished': False, 'previous_summaries': [],
    }
    if mode == 'batch':
        selected = random.sample(students, min(count, len(students)))
        for index, student in enumerate(selected):
            questions = _make_group(student, templates, students)
            if questions:
                state['student_ids'] = [s.id for s in selected[index:]]
                break
        else:
            return False, (400, '当前学生资料无法生成可作答的题目')
    else:
        group = _random_group(record.user_id, students, templates)
        if group is None:
            _clear_session(record)
            return True, {'session_id': '', 'questions': [], 'progress': _calc_progress(record.user_id),
                          'message': '暂无可练习的题目，可尝试多人练习或重置进度'}
        student, questions = group
    _fill_group(state, student, questions)
    record.data = state
    _save(record, renew_id=True)
    return True, _public_session(record)


@transaction.atomic
def start_practice(user_id, advisor_name, *, feedback='immediate', restart=False):
    record, _ = PracticeSession.objects.select_for_update().get_or_create(user_id=user_id)
    if not restart and record.expires_at and record.expires_at > timezone.now() and not record.data['is_finished']:
        return resume_practice(user_id)
    return _start_group(record, 'random', feedback, 1)


@transaction.atomic
def start_batch_practice(user_id, advisor_name, count=10, *, feedback='immediate', restart=False):
    record, _ = PracticeSession.objects.select_for_update().get_or_create(user_id=user_id)
    if not restart and record.expires_at and record.expires_at > timezone.now() and not record.data['is_finished']:
        return resume_practice(user_id)
    return _start_group(record, 'batch', feedback, count)


def resume_practice(user_id):
    record = _owned_session(user_id)
    if not record:
        return True, {'session_id': '', 'questions': [], 'progress': _calc_progress(user_id)}
    if _current_student(record) is None:
        return False, (409, '当前学生资料已变更，请重新开始练习')
    return True, _public_session(record)


def _current_student(record):
    return Student.objects.filter(
        id=record.data['student_xid'], advisor_id=record.user_id,
    ).first()


def _find_question(record, question_id):
    return next((q for q in record.data['questions'] if q['question_id'] == question_id), None)


def _grade(question, answer):
    kind = question['question_type']
    if kind in OBJECTIVE_TYPES:
        is_correct = _judge_objective_answer(answer, question['correct_answer'], kind)
    else:
        is_correct = None
    return {
        'question_id': question['question_id'],
        'user_answer': answer,
        'is_correct': is_correct,
        'correct_answer': question['correct_answer'],
        'reference_answer': question['reference_answer'],
        'analysis': question['analysis'],
    }


@transaction.atomic
def submit_answer(session_id, question_id, user_answer, user_id, advisor_name, answers=None):
    record = _owned_session(user_id, session_id, lock=True)
    if not record:
        return False, EXPIRED
    state = record.data
    if _current_student(record) is None:
        return False, (409, '当前学生资料已变更，请重新开始练习')

    entries = answers if answers is not None else [{'question_id': question_id, 'user_answer': user_answer}]
    if state['feedback'] == 'deferred' and answers is None:
        return False, (400, '模拟练习请提交整组答案')
    ids = [item['question_id'] for item in entries]
    if len(set(ids)) != len(ids):
        return False, (400, '同一题目只能提交一次')
    if state['feedback'] == 'deferred' and set(ids) != {q['question_id'] for q in state['questions']}:
        return False, (400, '请提交这一组的所有题目，未作答题目可留空')

    results = state['results']
    pending = []
    for entry in entries:
        qid = entry['question_id']
        question = _find_question(record, qid)
        if not question:
            return False, (400, '题目不属于当前练习组')
        answer = entry.get('user_answer', '').strip()
        existing = results.get(str(qid))
        if existing is not None:
            if existing['user_answer'] != answer:
                return False, (409, '该题已有记录，请刷新查看练习结果')
            continue
        if state['group_finished'] or state['is_finished']:
            return False, (409, '本组练习已结束')
        valid, message = _validate_answer_format(answer, question['question_type'])
        if not valid:
            return False, (400, message)
        if answer and question['question_type'] in OBJECTIVE_TYPES:
            labels = [label.strip() for label in answer.upper().replace('，', ',').split(',')]
            if len(set(labels)) != len(labels) or any(not question['options'].get(label) for label in labels):
                return False, (400, '请选择题目中有内容的选项')
        pending.append((question, _grade(question, answer)))

    template_ids = set(QuestionTemplate.objects.filter(
        id__in=[question['question_id'] for question, _ in pending],
    ).values_list('id', flat=True))
    for question, result in pending:
        qid = question['question_id']
        if qid in template_ids:
            progress, _ = PracticeProgress.objects.get_or_create(
                user_id=user_id, student_id=state['student_xid'], template_id=qid,
            )
            passed = result['is_correct'] is True or (
                question['question_type'] == 'essay' and bool(result['user_answer'])
            )
            if passed and not progress.is_passed:
                progress.is_passed = True
                progress.save(update_fields=['is_passed', 'updated_at'])
        results[str(qid)] = result
    if len(results) == len(state['questions']):
        state['group_finished'] = True
    _save(record)
    if answers is None:
        return True, results[str(question_id)]
    return True, {'results': [results[str(qid)] for qid in ids], 'session': _public_session(record)}


def view_answer(session_id, question_id, user_id, advisor_name):
    record = _owned_session(user_id, session_id)
    if not record:
        return False, EXPIRED
    if _current_student(record) is None:
        return False, (409, '当前学生资料已变更，请重新开始练习')
    question = _find_question(record, question_id)
    if not question:
        return False, (400, '题目不属于当前练习组')
    result = record.data['results'].get(str(question_id))
    if result:
        return True, result
    if record.data['feedback'] == 'deferred' and not record.data['group_finished']:
        return False, (409, '提交整组答案后可查看解析')
    return True, _grade(question, '')


@transaction.atomic
def finish_practice(session_id, user_id):
    record = _owned_session(user_id, session_id, lock=True)
    if not record:
        return False, EXPIRED
    if _current_student(record) is None:
        return False, (409, '当前学生资料已变更，请重新开始练习')
    record.data.update(is_finished=True, group_finished=True)
    _save(record)
    return True, _public_session(record)


@transaction.atomic
def _advance(session_id, user_id, mode):
    record = _owned_session(user_id, session_id, lock=True)
    if not record:
        return False, EXPIRED
    state = record.data
    if state['mode'] != mode:
        return False, (400, '练习模式不匹配')
    if state['is_finished']:
        return True, _public_session(record)
    if not state['group_finished']:
        return False, (409, '请完成本组练习后继续')

    students = list(Student.objects.filter(advisor_id=user_id))
    templates = list(QuestionTemplate.objects.filter(is_active=True).order_by('id'))
    group = None
    if mode == 'batch':
        by_id = {s.id: s for s in students}
        for index in range(state['current_index'] + 1, len(state['student_ids'])):
            student = by_id.get(state['student_ids'][index])
            if student is not None and (questions := _make_group(student, templates, students)):
                state['current_index'] = index
                group = (student, questions)
                break
    else:
        group = _random_group(user_id, students, templates, exclude=state['student_xid'])
    if group is None:
        state['is_finished'] = True
    else:
        if mode == 'batch':
            state['previous_summaries'].append(_summary(state))
        _fill_group(state, *group)
        state.update(group_finished=False, is_finished=False)
    _save(record, renew_id=group is not None)
    return True, _public_session(record)


def next_group(session_id, user_id, advisor_name):
    return _advance(session_id, user_id, 'random')


def next_person(session_id, user_id, advisor_name):
    return _advance(session_id, user_id, 'batch')


def get_batch_progress(session_id, user_id):
    record = _owned_session(user_id, session_id)
    if not record:
        return False, EXPIRED
    if record.data['mode'] != 'batch':
        return False, (400, '该会话不是多人练习')
    if _current_student(record) is None:
        return False, (409, '当前学生资料已变更，请重新开始练习')
    return True, _public_session(record)


def _clear_session(record):
    record.session_id = ''
    record.data = {}
    record.expires_at = None
    record.save(update_fields=['session_id', 'data', 'expires_at'])


@transaction.atomic
def reset_progress(user_id):
    record, _ = PracticeSession.objects.select_for_update().get_or_create(user_id=user_id)
    PracticeProgress.objects.filter(user_id=user_id).delete()
    _clear_session(record)
    return True, {}


def get_practice_result(user_id, advisor_name):
    templates = {
        template.id: _resolve_generated_question_type(template)
        for template in QuestionTemplate.objects.filter(is_active=True).only('id', 'question_type', 'param_field')
    }
    student_count = Student.objects.filter(advisor_id=user_id).count()
    total = student_count * len(templates)
    progress = PracticeProgress.objects.filter(
        user_id=user_id, student__advisor_id=user_id, template_id__in=templates,
    )
    passed = progress.filter(is_passed=True).count()
    wrong = dict.fromkeys(OBJECTIVE_TYPES, 0)
    pending_counts = progress.filter(is_passed=False).values('template_id').annotate(count=models.Count('id'))
    for pending in pending_counts:
        kind = templates[pending['template_id']]
        if kind in wrong:
            wrong[kind] += pending['count']
    return True, {
        'total_questions': total, 'passed_questions': passed,
        'progress': round(passed / total, 4) if total else 0,
        'wrong_distribution': wrong, 'redo_count': sum(wrong.values()),
    }


def get_favorites_list(user_id, advisor_name, page=1, size=10, sort_type='time_desc', keyword=''):
    records = PracticeFavorite.objects.filter(user_id=user_id, student__advisor_id=user_id)
    if keyword:
        records = records.filter(student__name__icontains=keyword)
    order = {
        'time_asc': ('created_at', 'id'),
        'name_asc': ('student__name', '-created_at', '-id'),
    }.get(sort_type, ('-created_at', '-id'))
    records = records.select_related('student', 'template').order_by(*order)
    total = records.count()
    pages = max(1, math.ceil(total / size))
    page = min(page, pages)
    items = records[(page - 1) * size:page * size]
    return True, {
        'list': [{
            'favorite_id': item.id, 'student_xid': item.student_id, 'student_name': item.student.name,
            'question_title': item.question_title or item.template.stem.replace('{name}', item.student.name),
            'question_type': item.question_type or item.template.question_type, 'options': item.options or {},
            'correct_answer': item.correct_answer or '',
            'create_time': timezone.localtime(item.created_at).strftime('%Y-%m-%d %H:%M:%S'),
        } for item in items],
        'total': total, 'pages': pages, 'page': page,
    }


@transaction.atomic
def add_favorite(session_id, question_id, user_id):
    record = _owned_session(user_id, session_id, lock=True)
    if not record:
        return False, EXPIRED
    student = _current_student(record)
    question = _find_question(record, question_id)
    if student is None or not question or not QuestionTemplate.objects.filter(id=question_id).exists():
        return False, (404, '题目或学生已不存在')
    item, _ = PracticeFavorite.objects.get_or_create(
        user_id=user_id, student=student, template_id=question_id,
        defaults={
            'question_title': question['title'][:500], 'question_type': question['question_type'],
            'options': question['options'], 'correct_answer': question['correct_answer'],
        },
    )
    return True, {'favorite_id': item.id}


def remove_favorite(favorite_id, user_id):
    """
    3.3 取消收藏
    参数:
        favorite_id: 收藏记录ID
        user_id: 辅导员用户ID
    """
    try:
        fav = PracticeFavorite.objects.get(id=favorite_id, user_id=user_id)
    except PracticeFavorite.DoesNotExist:
        return False, (404, "收藏记录不存在")
    fav.delete()
    return True, {}


def clear_favorites(user_id):
    """
    3.4 清空收藏
    参数:
        user_id: 辅导员用户ID
    """
    PracticeFavorite.objects.filter(user_id=user_id).delete()
    return True, {}


# ============================================================
# 3.5 收藏题目回放练习
# ============================================================

def replay_favorite(favorite_id, user_answer, user_id):
    item = PracticeFavorite.objects.select_related('student', 'template').filter(
        id=favorite_id, user_id=user_id, student__advisor_id=user_id,
    ).first()
    if item is None:
        return False, (404, '收藏记录不存在')
    question_type = item.question_type or item.template.question_type
    if question_type in OBJECTIVE_TYPES and not item.correct_answer:
        return False, (409, '这条旧收藏缺少答案，请从练习中重新收藏')
    valid, message = _validate_answer_format(user_answer, question_type)
    if not valid:
        return False, (400, message)
    is_correct = None
    if question_type in OBJECTIVE_TYPES:
        is_correct = _judge_objective_answer(user_answer, item.correct_answer, question_type)
    return True, {
        'favorite_id': item.id, 'is_correct': is_correct, 'correct_answer': item.correct_answer,
        'question_title': item.question_title, 'question_type': question_type,
        'reference_answer': _build_essay_reference_answer(ExamQuestion(student=item.student))
        if question_type == 'essay' else {},
    }


def practice_option_image(user_id, option, session_id=None, question_id=None, favorite_id=None):
    if favorite_id is not None:
        options = PracticeFavorite.objects.filter(
            id=favorite_id, user_id=user_id, student__advisor_id=user_id,
        ).values_list('options', flat=True).first()
    else:
        record = _owned_session(user_id, session_id)
        question = _find_question(record, question_id) if record and _current_student(record) else None
        options = question['options'] if question else None
    value = (options or {}).get(option)
    prefix = f"{settings.MEDIA_URL}students_photo/"
    if not isinstance(value, str) or not value.startswith(prefix) or not IMAGE_EXT_PATTERN.search(value):
        return None
    try:
        root = Path(settings.STUDENT_PHOTO_DIR).resolve()
        file = (root / value.removeprefix(prefix)).resolve()
        if file.is_relative_to(root) and file.is_file():
            response = FileResponse(file.open('rb'))
            response['Cache-Control'] = 'private, no-store'
            return response
    except (OSError, ValueError, RuntimeError):
        return None
    return None
