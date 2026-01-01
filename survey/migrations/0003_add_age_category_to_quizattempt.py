from django.db import migrations, models


def delete_attempts_without_age(apps, schema_editor):
    Attempt = apps.get_model("survey", "QuizAttempt")
    Attempt.objects.filter(age_category__isnull=True).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("survey", "0002_alter_quizattempt_gender_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="quizattempt",
            name="age_category",
            field=models.CharField(
                blank=True,
                choices=[
                    ("0-16", "0-16"),
                    ("17-25", "17-25"),
                    ("26-35", "26-35"),
                    ("36-45", "36-45"),
                    ("46-55", "46-55"),
                    ("56-70", "56-70"),
                    ("71-80", "71-80"),
                    ("80+", "80+"),
                ],
                max_length=8,
                null=True,
            ),
        ),
        migrations.RunPython(delete_attempts_without_age, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="quizattempt",
            name="age_category",
            field=models.CharField(
                choices=[
                    ("0-16", "0-16"),
                    ("17-25", "17-25"),
                    ("26-35", "26-35"),
                    ("36-45", "36-45"),
                    ("46-55", "46-55"),
                    ("56-70", "56-70"),
                    ("71-80", "71-80"),
                    ("80+", "80+"),
                ],
                max_length=8,
            ),
        ),
    ]
