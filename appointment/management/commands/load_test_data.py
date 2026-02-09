#!/usr/bin/env python
"""
Management command to load test data fixtures.
"""
from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Load test data fixtures for development and testing'

    def add_arguments(self, parser):
        parser.add_argument(
            '--fixture',
            type=str,
            default='test_data',
            help='Name of the fixture to load (default: test_data)'
        )

    def handle(self, *args, **options):
        fixture_name = options['fixture']
        
        self.stdout.write(self.style.NOTICE(f'Loading fixture: {fixture_name}'))
        
        try:
            call_command('loaddata', fixture_name)
            self.stdout.write(
                self.style.SUCCESS(f'Successfully loaded fixture: {fixture_name}')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error loading fixture: {e}')
            )
