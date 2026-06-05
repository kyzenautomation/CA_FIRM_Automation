"""
Background workers — scheduled jobs and queue consumers.

Local: APScheduler (in-process, no extra services).
Production: same APScheduler works fine for hundreds of clients;
            switch to Celery only when you need distributed workers.
"""
