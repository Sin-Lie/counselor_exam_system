# -*- coding: utf-8 -*-
# 学生表新增「是否在心理关注库」标记字段
# 布尔字段，NOT NULL，默认 False（数据库中对应 tinyint(1) NOT NULL）

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('system', '0003_student_advisor_username'),
    ]

    operations = [
        migrations.AddField(
            model_name='student',
            name='is_psychological_concern',
            field=models.BooleanField(default=False, verbose_name='是否在心理关注库'),
        ),
    ]
