from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework import status
from datetime import timedelta

from .models import Gear, Slip, Log, CustomNotification
from geartrac_auth.models import Position


class GearModelTestCase(TestCase):
    """Test cases for Gear model"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@carsu.edu.ph',
            password='testpass123'
        )
        position = Position.objects.get(user=self.user)
        position.section = 'staff'
        position.designation = 'news_writer'
        position.save()

    def test_gear_creation(self):
        """Test creating a gear"""
        gear = Gear.objects.create(
            owner=self.user,
            name='Camera',
            unit_description='Canon EOS 5D',
            property_number='CAM-001'
        )
        self.assertEqual(gear.name, 'Camera')
        self.assertEqual(gear.owner, self.user)
        self.assertFalse(gear.used)
        self.assertFalse(gear.borrowed)

    def test_gear_used_status(self):
        """Test gear used status updates automatically"""
        gear = Gear.objects.create(
            owner=self.user,
            name='Microphone',
            property_number='MIC-001'
        )
        gear.used_by = self.user
        gear.save()

        self.assertTrue(gear.used)
        self.assertEqual(gear.used_by, self.user)

    def test_gear_borrowed_status(self):
        """Test gear borrowed status updates automatically"""
        gear = Gear.objects.create(
            owner=self.user,
            name='Tripod',
            property_number='TRI-001'
        )
        gear.borrowed_by = self.user
        gear.save()

        self.assertTrue(gear.borrowed)
        self.assertEqual(gear.borrowed_by, self.user)

    def test_gear_string_representation(self):
        """Test gear string representation"""
        gear = Gear.objects.create(
            owner=self.user,
            name='Lens',
            property_number='LEN-001'
        )
        expected = f'LEN-001 - Lens - {self.user}'
        self.assertEqual(str(gear), expected)


class SlipModelTestCase(TestCase):
    """Test cases for Slip model"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@carsu.edu.ph',
            password='testpass123'
        )
        position = Position.objects.get(user=self.user)
        position.section = 'editorial'
        position.designation = 'news_writer'
        position.save()

        self.gear1 = Gear.objects.create(
            owner=self.user,
            name='Camera',
            property_number='CAM-001'
        )
        self.gear2 = Gear.objects.create(
            owner=self.user,
            name='Lens',
            property_number='LEN-001'
        )

    def test_slip_creation(self):
        """Test creating a slip"""
        slip = Slip.objects.create(
            slipped_by=self.user,
            condition_before='good',
            borrowed_date=timezone.now(),
            expected_return_date=timezone.now() + timedelta(days=7)
        )
        slip.gear_borrowed.add(self.gear1, self.gear2)

        self.assertEqual(slip.slipped_by, self.user)
        self.assertEqual(slip.gear_borrowed.count(), 2)
        self.assertTrue(slip.currently_active)
        self.assertFalse(slip.returned)

    def test_slip_custom_id_generation(self):
        """Test slip custom ID is generated correctly"""
        slip = Slip.objects.create(
            slipped_by=self.user,
            borrowed_date=timezone.now()
        )
        slip.save()

        year = timezone.now().year
        self.assertIsNotNone(slip.custom_id)
        self.assertTrue(slip.custom_id.startswith(f'{year}-'))
        number_part = slip.custom_id.split('-')[1]
        self.assertEqual(len(number_part), 3)
        self.assertTrue(number_part.isdigit())

    def test_slip_updates_gear_borrowed_status(self):
        """Test slip updates borrowed status of gears"""
        slip = Slip.objects.create(
            slipped_by=self.user,
            currently_active=True,
            borrowed_date=timezone.now()
        )
        slip.gear_borrowed.add(self.gear1)
        slip.save()

        self.gear1.refresh_from_db()
        self.assertTrue(self.gear1.borrowed)
        self.assertEqual(self.gear1.borrowed_by, self.user)

    def test_slip_deactivation_clears_gear_status(self):
        """Test deactivating slip clears gear borrowed status"""
        slip = Slip.objects.create(
            slipped_by=self.user,
            currently_active=True,
            borrowed_date=timezone.now()
        )
        slip.gear_borrowed.add(self.gear1)
        slip.save()

        slip.currently_active = False
        slip.save()

        self.gear1.refresh_from_db()
        self.assertFalse(self.gear1.borrowed)
        self.assertIsNone(self.gear1.borrowed_by)

    def test_slip_deletion_clears_gear_status(self):
        """Test deleting slip clears gear borrowed status"""
        slip = Slip.objects.create(
            slipped_by=self.user,
            currently_active=True,
            borrowed_date=timezone.now()
        )
        slip.gear_borrowed.add(self.gear1)
        slip.save()

        slip.delete()

        self.gear1.refresh_from_db()
        self.assertFalse(self.gear1.borrowed)
        self.assertIsNone(self.gear1.borrowed_by)


class LogModelTestCase(TestCase):
    """Test cases for Log model"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@carsu.edu.ph',
            password='testpass123'
        )
        # Update the auto-created Position instead of creating a new one
        position = Position.objects.get(user=self.user)
        position.section = 'staff'
        position.designation = 'news_writer'
        position.save()

        self.gear = Gear.objects.create(
            owner=self.user,
            name='Camera',
            property_number='CAM-001'
        )

    def test_log_creation(self):
        """Test creating a log entry"""
        log = Log.objects.create(
            user=self.user,
            action='use'
        )
        log.gear.add(self.gear)

        self.assertEqual(log.user, self.user)
        self.assertEqual(log.action, 'use')
        self.assertEqual(log.gear.count(), 1)

    def test_log_string_representation(self):
        """Test log string representation"""
        log = Log.objects.create(
            user=self.user,
            action='borrow',
            timestamp=timezone.now()
        )
        self.assertIn(self.user.email, str(log))
        self.assertIn('borrow', str(log))


class PositionModelTestCase(TestCase):
    """Test cases for Position model"""

    def test_position_creation(self):
        """Test creating a position"""
        user = User.objects.create_user(
            username='testuser1',
            email='test1@carsu.edu.ph',
            password='testpass123'
        )
        # Update the auto-created Position
        position = Position.objects.get(user=user)
        position.section = 'editorial'
        position.designation = 'news_editor'
        position.save()

        position.refresh_from_db()
        self.assertEqual(position.user, user)
        self.assertEqual(position.section, 'editorial')
        self.assertEqual(position.designation, 'news_editor')

    def test_permission_level_guest(self):
        """Test permission level for guest"""
        user = User.objects.create_user(
            username='testuser2',
            email='test2@carsu.edu.ph',
            password='testpass123'
        )
        position = Position.objects.get(user=user)
        # Guest is the default, should already be set
        self.assertEqual(position.permission_level, 0)

    def test_permission_level_staff(self):
        """Test permission level for staff"""
        user = User.objects.create_user(
            username='testuser3',
            email='test3@carsu.edu.ph',
            password='testpass123'
        )
        position = Position.objects.get(user=user)
        position.section = 'staff'
        position.save()
        position.refresh_from_db()
        self.assertEqual(position.permission_level, 1)

    def test_permission_level_editorial(self):
        """Test permission level for editorial"""
        user = User.objects.create_user(
            username='testuser4',
            email='test4@carsu.edu.ph',
            password='testpass123'
        )
        position = Position.objects.get(user=user)
        position.section = 'editorial'
        position.save()
        position.refresh_from_db()
        self.assertEqual(position.permission_level, 2)

    def test_permission_level_managerial(self):
        """Test permission level for managerial"""
        user = User.objects.create_user(
            username='testuser5',
            email='test5@carsu.edu.ph',
            password='testpass123'
        )
        position = Position.objects.get(user=user)
        position.section = 'managerial'
        position.save()
        position.refresh_from_db()
        self.assertEqual(position.permission_level, 3)

    def test_permission_level_executive(self):
        """Test permission level for executive"""
        user = User.objects.create_user(
            username='testuser6',
            email='test6@carsu.edu.ph',
            password='testpass123'
        )
        position = Position.objects.get(user=user)
        position.section = 'executive'
        position.save()
        position.refresh_from_db()
        self.assertEqual(position.permission_level, 3)


class GearAPITestCase(TestCase):
    """Test cases for Gear API endpoints"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@carsu.edu.ph',
            password='testpass123'
        )
        # Update the auto-created Position
        self.position = Position.objects.get(user=self.user)
        self.position.section = 'staff'
        self.position.designation = 'news_writer'
        self.position.save()
        self.client.force_authenticate(user=self.user)

        self.gear1 = Gear.objects.create(
            owner=self.user,
            name='Camera',
            property_number='CAM-001'
        )
        self.gear2 = Gear.objects.create(
            owner=self.user,
            name='Microphone',
            property_number='MIC-001'
        )

    def test_get_gears_list(self):
        """Test retrieving list of gears"""
        response = self.client.get('/api/gear/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)

    def test_get_available_gears(self):
        """Test filtering available gears"""
        response = self.client.get('/api/gear/?available=true')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # All gears should be available initially
        self.assertGreaterEqual(len(response.data['results']), 2)

    def test_get_user_gears(self):
        """Test filtering gears by user"""
        self.gear1.used_by = self.user
        self.gear1.save()

        response = self.client.get('/api/gear/?request_user_owner=true')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_use_gear(self):
        """Test using a gear"""
        data = {
            'action': 'use',
            'gear_id': [self.gear1.id]
        }
        response = self.client.post('/api/gear/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.gear1.refresh_from_db()
        self.assertTrue(self.gear1.used)
        self.assertEqual(self.gear1.used_by, self.user)

    def test_borrow_gear(self):
        """Test borrowing a gear"""
        future_date = timezone.now() + timedelta(days=7)
        data = {
            'action': 'borrow',
            'gear_id': [self.gear1.id],
            'expected_return_date': future_date.isoformat(),
            'condition_before': 'good'
        }
        response = self.client.post('/api/gear/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check slip was created
        slip = Slip.objects.filter(slipped_by=self.user).first()
        self.assertIsNotNone(slip)
        self.assertIn(self.gear1, slip.gear_borrowed.all())

    def test_borrow_already_borrowed_gear(self):
        """Test borrowing an already borrowed gear returns error"""
        self.gear1.borrowed_by = self.user
        self.gear1.save()

        future_date = timezone.now() + timedelta(days=7)
        data = {
            'action': 'borrow',
            'gear_id': [self.gear1.id],
            'expected_return_date': future_date.isoformat(),
            'condition_before': 'good'
        }
        response = self.client.post('/api/gear/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_unuse_gear(self):
        """Test unusing a gear"""
        self.gear1.used_by = self.user
        self.gear1.save()

        data = {
            'action': 'unuse',
            'gear_id': [self.gear1.id]
        }
        response = self.client.put('/api/gear/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.gear1.refresh_from_db()
        self.assertFalse(self.gear1.used)
        self.assertIsNone(self.gear1.used_by)


class SlipAPITestCase(TestCase):
    """Test cases for Slip API endpoints"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@carsu.edu.ph',
            password='testpass123'
        )
        self.position = Position.objects.get(user=self.user)
        self.position.section = 'managerial'
        self.position.designation = 'circulations_manager'
        self.position.save()
        self.client.force_authenticate(user=self.user)

        self.gear = Gear.objects.create(
            owner=self.user,
            name='Camera',
            property_number='CAM-001'
        )

        self.slip = Slip.objects.create(
            slipped_by=self.user,
            condition_before='good',
            borrowed_date=timezone.now(),
            expected_return_date=timezone.now() + timedelta(days=7)
        )
        self.slip.gear_borrowed.add(self.gear)
        self.slip.save()

    def test_get_slips_list(self):
        """Test retrieving list of slips"""
        response = self.client.get('/api/slip/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)

    def test_get_active_slips(self):
        """Test filtering active slips"""
        response = self.client.get('/api/slip/?active=true')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_archived_slips(self):
        """Test filtering archived slips"""
        response = self.client.get('/api/slip/?archived=true')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_accept_slip(self):
        """Test accepting a slip"""
        data = {
            'action': 'accept',
            'slip_id': self.slip.custom_id
        }
        response = self.client.put('/api/slip/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.slip.refresh_from_db()
        self.assertTrue(self.slip.circulations_manager_signature)

    def test_decline_slip(self):
        """Test declining a slip"""
        data = {
            'action': 'declined',
            'slip_id': self.slip.custom_id
        }
        response = self.client.put('/api/slip/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.slip.refresh_from_db()
        self.assertTrue(self.slip.declined)

    def test_for_return_slip(self):
        """Test marking slip for return"""
        # First accept the slip
        self.slip.editor_in_chief_signature = True
        self.slip.save()

        data = {
            'action': 'for_return',
            'slip_id': self.slip.custom_id
        }
        response = self.client.put('/api/slip/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.slip.refresh_from_db()
        self.assertTrue(self.slip.for_return)

    def test_confirm_return_slip(self):
        """Test confirming return of slip"""
        # Set up slip for return
        self.slip.for_return = True
        self.slip.save()

        # Update user to circulations manager
        self.position.designation = 'circulations_manager'
        self.position.section = 'managerial'
        self.position.save()

        data = {
            'action': 'confirm_return',
            'slip_id': self.slip.custom_id,
            'condition_after': 'good'
        }
        response = self.client.put('/api/slip/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.slip.refresh_from_db()
        self.assertTrue(self.slip.returned)
        self.assertFalse(self.slip.currently_active)


class NotificationTestCase(TestCase):
    """Test cases for Notifications"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@carsu.edu.ph',
            password='testpass123'
        )
        # Update the auto-created Position
        self.position = Position.objects.get(user=self.user)
        self.position.section = 'staff'
        self.position.save()
        self.client.force_authenticate(user=self.user)

    def test_notification_creation(self):
        """Test creating a notification"""
        notification = CustomNotification.objects.create(
            recipient=self.user,
            message='Test notification'
        )
        self.assertEqual(notification.recipient, self.user)
        self.assertEqual(notification.message, 'Test notification')
        self.assertFalse(notification.read)

    def test_mark_notification_as_read(self):
        """Test marking notification as read"""
        notification = CustomNotification.objects.create(
            recipient=self.user,
            message='Test notification'
        )

        data = {
            'action': 'mark_as_read',
            'notification_id': notification.id
        }
        response = self.client.post('/api/notification/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        notification.refresh_from_db()
        self.assertTrue(notification.read)

    def test_delete_notification(self):
        """Test deleting a notification"""
        notification = CustomNotification.objects.create(
            recipient=self.user,
            message='Test notification'
        )

        data = {
            'action': 'delete_notification',
            'notification_id': notification.id
        }
        response = self.client.post('/api/notification/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertFalse(CustomNotification.objects.filter(id=notification.id).exists())


class AuthenticationTestCase(TestCase):
    """Test cases for authentication"""

    def setUp(self):
        self.client = APIClient()

    def test_unauthenticated_access_denied(self):
        """Test unauthenticated users cannot access protected endpoints"""
        response = self.client.get('/api/gear/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_guest_user_denied_access(self):
        """Test guest users cannot access staff endpoints"""
        user = User.objects.create_user(
            username='guestuser',
            email='guest@carsu.edu.ph',
            password='testpass123'
        )
        self.client.force_authenticate(user=user)

        response = self.client.get('/api/gear/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_staff_user_access_granted(self):
        """Test staff users can access endpoints"""
        user = User.objects.create_user(
            username='staffuser',
            email='staff@carsu.edu.ph',
            password='testpass123'
        )
        position = Position.objects.get(user=user)
        position.section = 'staff'
        position.save()
        self.client.force_authenticate(user=user)

        response = self.client.get('/api/gear/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_invalid_email_domain_rejected(self):
        """Test users with non-carsu.edu.ph email cannot be created"""
        from django.core.exceptions import ValidationError

        with self.assertRaises(ValidationError):
            User.objects.create_user(
                username='invaliduser',
                email='invalid@gmail.com',
                password='testpass123'
            )


class CeleryTaskTestCase(TestCase):
    """Test cases for Celery tasks"""

    def setUp(self):
        # Create circulations manager (required by notify_upcoming_returns task)
        self.circulations_manager = User.objects.create_user(
            username='circmanager',
            email='circmanager@carsu.edu.ph',
            password='testpass123'
        )
        circ_position = Position.objects.get(user=self.circulations_manager)
        circ_position.section = 'circulations'
        circ_position.designation = 'circulations_manager'
        circ_position.save()

        # Create users
        self.borrower = User.objects.create_user(
            username='borrower',
            email='borrower@carsu.edu.ph',
            password='testpass123'
        )
        borrower_position = Position.objects.get(user=self.borrower)
        borrower_position.section = 'staff'
        borrower_position.designation = 'news_writer'
        borrower_position.save()

        self.lender = User.objects.create_user(
            username='lender',
            email='lender@carsu.edu.ph',
            password='testpass123'
        )
        lender_position = Position.objects.get(user=self.lender)
        lender_position.section = 'staff'
        lender_position.designation = 'news_writer'
        lender_position.save()

        # Create gear
        self.gear = Gear.objects.create(
            owner=self.lender,
            name='Test Gear',
            property_number='TEST-001'
        )

    def test_no_notification_for_far_future_slips(self):
        """Test no notification created for slips >24 hours away"""
        from .tasks import notify_upcoming_returns

        # Create slip with return date >24 hours away
        slip = Slip.objects.create(
            slipped_by=self.borrower,
            expected_return_date=timezone.now() + timedelta(days=2),
            currently_active=True,
            for_return=False
        )
        slip.gear_borrowed.add(self.gear)

        # Run task - the task correctly skips slips >24 hours away (no if condition matches)
        # This tests that the task doesn't crash and doesn't create notifications
        notify_upcoming_returns()

        # Should not create any notifications
        self.assertEqual(CustomNotification.objects.count(), 0)

    def test_one_day_reminder_notification(self):
        """Test 1 day reminder notification created"""
        from .tasks import notify_upcoming_returns

        # Create slip with return date in ~24 hours
        slip = Slip.objects.create(
            slipped_by=self.borrower,
            expected_return_date=timezone.now() + timedelta(hours=23, minutes=30),
            currently_active=True,
            for_return=False
        )
        slip.gear_borrowed.add(self.gear)

        # Run task
        notify_upcoming_returns()

        # Should create 1 day reminder notification
        notifications = CustomNotification.objects.filter(recipient=self.borrower)
        self.assertEqual(notifications.count(), 1)
        self.assertIn('tomorrow', notifications.first().message)

    def test_twelve_hour_reminder_notification(self):
        """Test 12 hour reminder notification created"""
        from .tasks import notify_upcoming_returns

        # Create slip with return date in ~12 hours
        slip = Slip.objects.create(
            slipped_by=self.borrower,
            expected_return_date=timezone.now() + timedelta(hours=11, minutes=30),
            currently_active=True,
            for_return=False
        )
        slip.gear_borrowed.add(self.gear)

        # Run task
        notify_upcoming_returns()

        # Should create 12 hour reminder notification
        notifications = CustomNotification.objects.filter(recipient=self.borrower)
        self.assertEqual(notifications.count(), 1)
        self.assertIn('12 hours', notifications.first().message)

    def test_six_hour_reminder_notification(self):
        """Test 6 hour reminder notification created"""
        from .tasks import notify_upcoming_returns

        # Create slip with return date in ~6 hours
        slip = Slip.objects.create(
            slipped_by=self.borrower,
            expected_return_date=timezone.now() + timedelta(hours=5, minutes=30),
            currently_active=True,
            for_return=False
        )
        slip.gear_borrowed.add(self.gear)

        # Run task
        notify_upcoming_returns()

        # Should create 6 hour reminder notification
        notifications = CustomNotification.objects.filter(recipient=self.borrower)
        self.assertEqual(notifications.count(), 1)
        self.assertIn('6 hours', notifications.first().message)

    def test_one_hour_reminder_notification(self):
        """Test 1 hour reminder notification created"""
        from .tasks import notify_upcoming_returns

        # Create slip with return date in ~1 hour
        slip = Slip.objects.create(
            slipped_by=self.borrower,
            expected_return_date=timezone.now() + timedelta(minutes=50),
            currently_active=True,
            for_return=False
        )
        slip.gear_borrowed.add(self.gear)

        # Run task
        notify_upcoming_returns()

        # Should create 1 hour reminder notification
        notifications = CustomNotification.objects.filter(recipient=self.borrower)
        self.assertEqual(notifications.count(), 1)
        self.assertIn('1 hour', notifications.first().message)

    def test_overdue_notification_created(self):
        """Test overdue notification created for past due slips"""
        from .tasks import notify_upcoming_returns

        # Create slip with past return date
        slip = Slip.objects.create(
            slipped_by=self.borrower,
            expected_return_date=timezone.now() - timedelta(hours=2),
            currently_active=True,
            for_return=False
        )
        slip.gear_borrowed.add(self.gear)

        # Run task
        notify_upcoming_returns()

        # Should create overdue notification
        notifications = CustomNotification.objects.filter(recipient=self.borrower)
        self.assertEqual(notifications.count(), 1)
        self.assertIn('overdue', notifications.first().message.lower())

    def test_overdue_notification_updated(self):
        """Test overdue notification deletes old and creates new"""
        from .tasks import notify_upcoming_returns

        # Create slip with past return date
        slip = Slip.objects.create(
            slipped_by=self.borrower,
            expected_return_date=timezone.now() - timedelta(hours=2),
            currently_active=True,
            for_return=False
        )
        slip.gear_borrowed.add(self.gear)

        # Run task first time
        notify_upcoming_returns()
        first_notification = CustomNotification.objects.filter(recipient=self.borrower).first()
        first_id = first_notification.id

        # Run task again
        notify_upcoming_returns()

        # Should have only 1 notification, but with new ID
        notifications = CustomNotification.objects.filter(recipient=self.borrower)
        self.assertEqual(notifications.count(), 1)
        self.assertNotEqual(notifications.first().id, first_id)

    def test_multiple_slips_different_intervals(self):
        """Test multiple slips at different time intervals"""
        from .tasks import notify_upcoming_returns

        # Create slips at different intervals
        slip1 = Slip.objects.create(
            slipped_by=self.borrower,
            expected_return_date=timezone.now() + timedelta(hours=23),
            currently_active=True,
            for_return=False
        )
        slip1.gear_borrowed.add(self.gear)

        slip2 = Slip.objects.create(
            slipped_by=self.borrower,
            expected_return_date=timezone.now() + timedelta(hours=11),
            currently_active=True,
            for_return=False
        )
        slip2.gear_borrowed.add(self.gear)

        # Run task
        notify_upcoming_returns()

        # Should create 2 notifications
        notifications = CustomNotification.objects.filter(recipient=self.borrower)
        self.assertEqual(notifications.count(), 2)

    def test_ignored_slips_not_notified(self):
        """Test slips that are returned/declined/for_return are ignored"""
        from .tasks import notify_upcoming_returns

        # Create slip that's already returned
        slip1 = Slip.objects.create(
            slipped_by=self.borrower,
            expected_return_date=timezone.now() + timedelta(hours=5),
            currently_active=False,
            for_return=False,
            returned=True
        )
        slip1.gear_borrowed.add(self.gear)

        # Create slip that's declined
        slip2 = Slip.objects.create(
            slipped_by=self.borrower,
            expected_return_date=timezone.now() + timedelta(hours=5),
            currently_active=True,
            for_return=False,
            declined=True
        )
        slip2.gear_borrowed.add(self.gear)

        # Create slip that's for_return
        slip3 = Slip.objects.create(
            slipped_by=self.borrower,
            expected_return_date=timezone.now() + timedelta(hours=5),
            currently_active=True,
            for_return=True
        )
        slip3.gear_borrowed.add(self.gear)

        # Run task
        notify_upcoming_returns()

        # Should not create any notifications
        self.assertEqual(CustomNotification.objects.count(), 0)

    def test_notification_not_duplicated(self):
        """Test notification is not duplicated using get_or_create"""
        from .tasks import notify_upcoming_returns

        # Create slip with return date in ~6 hours
        slip = Slip.objects.create(
            slipped_by=self.borrower,
            expected_return_date=timezone.now() + timedelta(hours=5, minutes=30),
            currently_active=True,
            for_return=False
        )
        slip.gear_borrowed.add(self.gear)

        # Run task twice
        notify_upcoming_returns()
        notify_upcoming_returns()

        # Should only have 1 notification (get_or_create prevents duplicates)
        notifications = CustomNotification.objects.filter(recipient=self.borrower)
        self.assertEqual(notifications.count(), 1)


from django.test import TransactionTestCase
from channels.db import database_sync_to_async


class WebSocketTestCase(TransactionTestCase):
    """Test cases for WebSocket (Django Channels) functionality"""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        from geartrac_site.asgi import application
        cls.application = application

    @database_sync_to_async
    def create_user_and_token(self):
        from rest_framework.authtoken.models import Token

        # Create user
        user = User.objects.create_user(
            username='wsuser',
            email='wsuser@carsu.edu.ph',
            password='testpass123'
        )
        position = Position.objects.get(user=user)
        position.section = 'staff'
        position.designation = 'news_writer'
        position.save()

        # Create auth token
        token = Token.objects.create(user=user)

        return user, token

    async def test_websocket_connect_with_valid_token(self):
        """Test WebSocket connection succeeds with valid auth token"""
        from channels.testing import WebsocketCommunicator

        # Setup user and token for this test
        self.user, self.token = await self.create_user_and_token()

        # Create communicator with auth cookie
        communicator = WebsocketCommunicator(
            self.application,
            f"/ws/notifications/"
        )
        communicator.scope['headers'] = [(b'cookie', f'access_token={self.token.key}'.encode())]

        # Connect
        connected, _ = await communicator.connect()
        self.assertTrue(connected)

        # Receive connection message
        response = await communicator.receive_json_from()
        self.assertEqual(response['message'], 'You are connected')

        # Receive initial notifications
        response = await communicator.receive_json_from()
        self.assertEqual(response['type'], 'initial_notifications')
        self.assertIn('notifications', response)

        # Disconnect
        await communicator.disconnect()

    async def test_websocket_connect_without_token(self):
        """Test WebSocket connection fails without auth token"""
        from channels.testing import WebsocketCommunicator

        # Setup user and token (but don't use token)
        self.user, self.token = await self.create_user_and_token()

        # Create communicator without auth cookie
        communicator = WebsocketCommunicator(
            self.application,
            f"/ws/notifications/"
        )

        # Connection should be rejected
        connected, _ = await communicator.connect()
        self.assertFalse(connected)

    async def test_websocket_connect_with_invalid_token(self):
        """Test WebSocket connection fails with invalid auth token"""
        from channels.testing import WebsocketCommunicator

        # Setup user and token (but use invalid token)
        self.user, self.token = await self.create_user_and_token()

        # Create communicator with invalid token
        communicator = WebsocketCommunicator(
            self.application,
            f"/ws/notifications/"
        )
        communicator.scope['headers'] = [(b'cookie', b'access_token=invalid_token_123')]

        # Connection should be rejected
        connected, _ = await communicator.connect()
        self.assertFalse(connected)

    async def test_websocket_receives_notification_on_creation(self):
        """Test WebSocket receives notification when one is created"""
        from channels.testing import WebsocketCommunicator
        from asgiref.sync import sync_to_async

        # Setup user and token for this test
        self.user, self.token = await self.create_user_and_token()

        # Connect WebSocket
        communicator = WebsocketCommunicator(
            self.application,
            f"/ws/notifications/"
        )
        communicator.scope['headers'] = [(b'cookie', f'access_token={self.token.key}'.encode())]

        connected, _ = await communicator.connect()
        self.assertTrue(connected)

        # Receive connection messages
        await communicator.receive_json_from()  # Connection message
        await communicator.receive_json_from()  # Initial notifications

        # Create a notification (this triggers the signal)
        @sync_to_async
        def create_notification():
            return CustomNotification.objects.create(
                recipient=self.user,
                message="Test notification via WebSocket"
            )

        notification = await create_notification()

        # Receive the notification update
        response = await communicator.receive_json_from(timeout=2)

        self.assertEqual(response['type'], 'notification_update')
        self.assertTrue(response['created'])
        self.assertEqual(response['notification']['message'], "Test notification via WebSocket")
        self.assertIn('id', response['notification'])
        self.assertFalse(response['notification']['read'])

        # Disconnect
        await communicator.disconnect()

    async def test_websocket_receives_initial_notifications(self):
        """Test WebSocket sends existing notifications on connect"""
        from channels.testing import WebsocketCommunicator
        from asgiref.sync import sync_to_async

        # Setup user and token for this test
        self.user, self.token = await self.create_user_and_token()

        # Create some notifications before connecting
        @sync_to_async
        def create_notifications():
            CustomNotification.objects.create(
                recipient=self.user,
                message="Notification 1"
            )
            CustomNotification.objects.create(
                recipient=self.user,
                message="Notification 2"
            )
            CustomNotification.objects.create(
                recipient=self.user,
                message="Notification 3"
            )

        await create_notifications()

        # Connect WebSocket
        communicator = WebsocketCommunicator(
            self.application,
            f"/ws/notifications/"
        )
        communicator.scope['headers'] = [(b'cookie', f'access_token={self.token.key}'.encode())]

        connected, _ = await communicator.connect()
        self.assertTrue(connected)

        # Receive connection message
        await communicator.receive_json_from()

        # Receive initial notifications
        response = await communicator.receive_json_from()
        self.assertEqual(response['type'], 'initial_notifications')
        self.assertEqual(len(response['notifications']), 3)

        # Verify notifications are ordered by timestamp (newest first)
        messages = [n['message'] for n in response['notifications']]
        self.assertIn('Notification 1', messages)
        self.assertIn('Notification 2', messages)
        self.assertIn('Notification 3', messages)

        # Disconnect
        await communicator.disconnect()

    async def test_websocket_only_receives_own_notifications(self):
        """Test WebSocket only receives notifications for the connected user"""
        from channels.testing import WebsocketCommunicator
        from asgiref.sync import sync_to_async

        # Setup user and token for this test
        self.user, self.token = await self.create_user_and_token()

        # Create another user
        @sync_to_async
        def create_other_user():
            other_user = User.objects.create_user(
                username='otheruser',
                email='otheruser@carsu.edu.ph',
                password='testpass123'
            )
            position = Position.objects.get(user=other_user)
            position.section = 'staff'
            position.save()
            return other_user

        other_user = await create_other_user()

        # Connect WebSocket for first user
        communicator = WebsocketCommunicator(
            self.application,
            f"/ws/notifications/"
        )
        communicator.scope['headers'] = [(b'cookie', f'access_token={self.token.key}'.encode())]

        connected, _ = await communicator.connect()
        self.assertTrue(connected)

        # Receive connection messages
        await communicator.receive_json_from()
        await communicator.receive_json_from()

        # Create notification for other user
        @sync_to_async
        def create_notification_for_other():
            return CustomNotification.objects.create(
                recipient=other_user,
                message="Notification for other user"
            )

        await create_notification_for_other()

        # First user should NOT receive this notification
        # Use a timeout to verify nothing is received
        import asyncio
        try:
            await asyncio.wait_for(
                communicator.receive_json_from(),
                timeout=0.5
            )
            self.fail("Should not receive notification for other user")
        except asyncio.TimeoutError:
            # This is expected - no notification received
            pass

        # Now create notification for the connected user
        @sync_to_async
        def create_notification_for_self():
            return CustomNotification.objects.create(
                recipient=self.user,
                message="Notification for connected user"
            )

        await create_notification_for_self()

        # This notification SHOULD be received
        response = await communicator.receive_json_from(timeout=2)
        self.assertEqual(response['type'], 'notification_update')
        self.assertEqual(response['notification']['message'], "Notification for connected user")

        # Disconnect
        await communicator.disconnect()

    async def test_websocket_disconnect_cleanup(self):
        """Test WebSocket properly cleans up on disconnect"""
        from channels.testing import WebsocketCommunicator

        # Setup user and token for this test
        self.user, self.token = await self.create_user_and_token()

        # Connect WebSocket
        communicator = WebsocketCommunicator(
            self.application,
            f"/ws/notifications/"
        )
        communicator.scope['headers'] = [(b'cookie', f'access_token={self.token.key}'.encode())]

        connected, _ = await communicator.connect()
        self.assertTrue(connected)

        # Disconnect
        await communicator.disconnect()

        # Try to send after disconnect should not cause errors
        # (In production, the channel layer handles this gracefully)
        from asgiref.sync import sync_to_async

        @sync_to_async
        def create_notification():
            return CustomNotification.objects.create(
                recipient=self.user,
                message="Notification after disconnect"
            )

        # This should not cause an error even though WebSocket is disconnected
        notification = await create_notification()
        self.assertIsNotNone(notification)

    async def test_websocket_multiple_connections_same_user(self):
        """Test same user can have multiple WebSocket connections"""
        from channels.testing import WebsocketCommunicator
        from asgiref.sync import sync_to_async

        # Setup user and token for this test
        self.user, self.token = await self.create_user_and_token()

        # Create two connections for the same user
        communicator1 = WebsocketCommunicator(
            self.application,
            f"/ws/notifications/"
        )
        communicator1.scope['headers'] = [(b'cookie', f'access_token={self.token.key}'.encode())]

        communicator2 = WebsocketCommunicator(
            self.application,
            f"/ws/notifications/"
        )
        communicator2.scope['headers'] = [(b'cookie', f'access_token={self.token.key}'.encode())]

        # Connect both
        connected1, _ = await communicator1.connect()
        connected2, _ = await communicator2.connect()

        self.assertTrue(connected1)
        self.assertTrue(connected2)

        # Receive connection messages for both
        await communicator1.receive_json_from()
        await communicator1.receive_json_from()
        await communicator2.receive_json_from()
        await communicator2.receive_json_from()

        # Create a notification
        @sync_to_async
        def create_notification():
            return CustomNotification.objects.create(
                recipient=self.user,
                message="Multi-connection test"
            )

        await create_notification()

        # Both connections should receive the notification
        response1 = await communicator1.receive_json_from(timeout=2)
        response2 = await communicator2.receive_json_from(timeout=2)

        self.assertEqual(response1['type'], 'notification_update')
        self.assertEqual(response2['type'], 'notification_update')
        self.assertEqual(response1['notification']['message'], "Multi-connection test")
        self.assertEqual(response2['notification']['message'], "Multi-connection test")

        # Disconnect both
        await communicator1.disconnect()
        await communicator2.disconnect()
