from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("orders", "0003_razorpay_payment_fields"),
    ]

    operations = [
        migrations.AlterField(
            model_name="order",
            name="payment_method",
            field=models.CharField(
                choices=[
                    ("cod", "Cash on delivery"),
                    ("online", "Online payment (Razorpay test)"),
                    ("demo", "Razorpay demo (simulated)"),
                ],
                max_length=10,
            ),
        ),
    ]
