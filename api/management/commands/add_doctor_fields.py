from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Add Availability_Mode and Status columns to Doctors table if they do not exist'

    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            # Check existing columns
            cursor.execute("SHOW COLUMNS FROM Doctors")
            existing_columns = [row[0] for row in cursor.fetchall()]

            if 'Availability_Mode' not in existing_columns:
                cursor.execute(
                    "ALTER TABLE Doctors ADD COLUMN Availability_Mode VARCHAR(20) DEFAULT 'Both'"
                )
                self.stdout.write(self.style.SUCCESS('Added Availability_Mode column'))
            else:
                self.stdout.write(self.style.WARNING('Availability_Mode column already exists'))

            if 'Status' not in existing_columns:
                cursor.execute(
                    "ALTER TABLE Doctors ADD COLUMN Status VARCHAR(20) DEFAULT 'Active'"
                )
                self.stdout.write(self.style.SUCCESS('Added Status column'))
            else:
                self.stdout.write(self.style.WARNING('Status column already exists'))

        self.stdout.write(self.style.SUCCESS('Doctor fields migration complete!'))
