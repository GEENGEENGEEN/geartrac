from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from geartrac_app.models import Gear, Log, Slip
from geartrac_auth.models import Position


MANAGER = {
    'username': 'geencaille.malaguena',
    'email': 'geencaille.malaguena@carsu.edu.ph',
    'first_name': 'Geencaille',
    'last_name': 'Malaguena',
    'section': 'managerial',
    'designation': 'circulations_manager',
}

# username, first, last, section, designation
BORROWERS = [
    ('maria.santos', 'Maria', 'Santos', 'staff', 'photojournalist'),
    ('juan.delacruz', 'Juan', 'Dela Cruz', 'staff', 'videojournalist'),
    ('ana.reyes', 'Ana', 'Reyes', 'editorial', 'news_editor'),
    ('paolo.mendoza', 'Paolo', 'Mendoza', 'staff', 'sports_writer'),
    ('liza.villanueva', 'Liza', 'Villanueva', 'staff', 'layout_artist'),
]

# key, name, description, property number, condition
GEARS = [
    ('a7', 'Sony A7 IV', 'Full-frame mirrorless camera body, 2 batteries, charger', 'TGP-CAM-001', 'great'),
    ('r6', 'Canon EOS R6', 'Full-frame mirrorless camera body, 1 battery', 'TGP-CAM-002', 'good'),
    ('g7', 'Panasonic Lumix G7', 'Micro Four Thirds camera, kit lens', 'TGP-CAM-003', 'bad'),
    ('rs3', 'DJI RS 3 Gimbal', '3-axis handheld gimbal stabilizer with case', 'TGP-GIM-001', 'great'),
    ('crane', 'Zhiyun Crane 2S', '3-axis handheld gimbal, tripod base included', 'TGP-GIM-002', 'good'),
    ('rf2470', 'Canon RF 24-70mm f/2.8', 'Standard zoom lens, hood and caps', 'TGP-LNS-001', 'great'),
    ('sig35', 'Sigma 35mm f/1.4 Art', 'Prime lens (E-mount), hood and caps', 'TGP-LNS-002', 'good'),
    ('sl60', 'Godox SL60W LED Light', 'Continuous LED video light with stand and reflector', 'TGP-LGT-001', 'good'),
    ('a120', 'Aputure 120d II', 'Daylight LED light, softbox and V-mount battery', 'TGP-LGT-002', 'great'),
    ('go2', 'Rode Wireless GO II', 'Dual-channel wireless mic kit (2 TX, 1 RX)', 'TGP-MIC-001', 'great'),
    ('vmp', 'Rode VideoMic Pro+', 'On-camera shotgun microphone with deadcat', 'TGP-MIC-002', 'good'),
    ('h5', 'Zoom H5 Recorder', 'Handheld audio recorder with XY mic capsule', 'TGP-MIC-003', 'good'),
    ('tri', 'Manfrotto 190 Tripod', 'Aluminium tripod with fluid video head', 'TGP-TRI-001', 'good'),
]


def at(days_ago, hour, minute=0):
    """A fixed time of day, N days before today (negative = in the future)."""
    base = timezone.localtime(timezone.now()) - timedelta(days=days_ago)
    return base.replace(hour=hour, minute=minute, second=0, microsecond=0)


def make_user(username, email, first, last, section, designation):
    user, _ = User.objects.get_or_create(
        username=username,
        defaults={'email': email, 'first_name': first, 'last_name': last},
    )
    user.email = email
    user.first_name = first
    user.last_name = last
    user.save()
    # The post_save signal creates a Guest position; give the user a real one.
    position, _ = Position.objects.get_or_create(user=user)
    position.section = section
    position.designation = designation
    position.save()
    return user


class Command(BaseCommand):
    help = 'Fill the database with demo gear, borrowers, borrower slips and logs. Safe to re-run.'

    @transaction.atomic
    def handle(self, *args, **options):
        # Start clean so re-running doesn't duplicate anything
        usernames = [b[0] for b in BORROWERS]
        User.objects.filter(username__in=usernames).delete()  # cascades their slips and logs
        Gear.objects.filter(property_number__startswith='TGP-').delete()

        manager = make_user(
            MANAGER['username'], MANAGER['email'], MANAGER['first_name'],
            MANAGER['last_name'], MANAGER['section'], MANAGER['designation'],
        )
        people = {}
        for username, first, last, section, designation in BORROWERS:
            email = f'{username}@carsu.edu.ph'
            people[username] = make_user(username, email, first, last, section, designation)

        gear = {}
        for key, name, description, number, condition in GEARS:
            gear[key] = Gear.objects.create(
                owner=manager, name=name, unit_description=description,
                property_number=number, condition=condition,
            )

        def slip(custom_id, who, items, *, borrowed, expected, returned_at=None, purpose,
                 signatures=3, state='active', condition_after='good'):
            """state: active | returned | for_return | declined"""
            s = Slip.objects.create(
                custom_id=custom_id,
                slipped_by=people[who],
                borrowed_date=borrowed,
                expected_return_date=expected,
                return_date=returned_at,
                purpose=purpose,
                condition_before='good',
                condition_after=condition_after,
                currently_active=state == 'active',
                for_return=state == 'for_return',
                returned=state == 'returned',
                declined=state == 'declined',
                circulations_manager_signature=signatures >= 1,
                managing_editor_signature=signatures >= 2,
                editor_in_chief_signature=signatures >= 3,
            )
            s.gear_borrowed.set([gear[k] for k in items])
            s.save()  # re-run save so gear picks up (or releases) the borrower
            return s

        def log(who, action, items, s, when):
            entry = Log.objects.create(user=people[who], action=action, slip=s, timestamp=when)
            entry.gear.set([gear[k] for k in items])

        # ---- Returned on time ------------------------------------------------
        items = ['a7', 'rf2470']
        s = slip('2026-101', 'maria.santos', items, borrowed=at(21, 9), expected=at(19, 17),
                 returned_at=at(19, 15), purpose='Coverage of the University Foundation Day.',
                 state='returned')
        log('maria.santos', 'borrow', items, s, at(21, 9))
        log('maria.santos', 'slip_confirmed', items, s, at(21, 10))
        log('maria.santos', 'for_return', items, s, at(19, 15))
        log('maria.santos', 'confirm_return', items, s, at(19, 15, 30))

        items = ['go2', 'vmp']
        s = slip('2026-102', 'juan.delacruz', items, borrowed=at(16, 8), expected=at(14, 17),
                 returned_at=at(14, 16), purpose='Recording the student council interview.',
                 state='returned')
        log('juan.delacruz', 'borrow', items, s, at(16, 8))
        log('juan.delacruz', 'slip_confirmed', items, s, at(16, 9))
        log('juan.delacruz', 'for_return', items, s, at(14, 16))
        log('juan.delacruz', 'confirm_return', items, s, at(14, 16, 20))

        # ---- Returned late ----------------------------------------------------
        items = ['rs3', 'r6']
        s = slip('2026-103', 'paolo.mendoza', items, borrowed=at(15, 7), expected=at(13, 17),
                 returned_at=at(11, 10), purpose='Intramurals basketball finals highlight reel.',
                 state='returned', condition_after='good')
        log('paolo.mendoza', 'borrow', items, s, at(15, 7))
        log('paolo.mendoza', 'slip_confirmed', items, s, at(15, 8))
        log('paolo.mendoza', 'for_return', items, s, at(11, 10))
        log('paolo.mendoza', 'confirm_return', items, s, at(11, 10, 40))

        items = ['a120', 'sl60']
        s = slip('2026-104', 'ana.reyes', items, borrowed=at(10, 13), expected=at(9, 17),
                 returned_at=at(7, 9), purpose='Studio portraits for the editorial board page.',
                 state='returned', condition_after='good')
        log('ana.reyes', 'borrow', items, s, at(10, 13))
        log('ana.reyes', 'slip_confirmed', items, s, at(10, 14))
        log('ana.reyes', 'for_return', items, s, at(7, 9))
        log('ana.reyes', 'confirm_return', items, s, at(7, 9, 25))

        # ---- Currently out: on schedule --------------------------------------
        items = ['a7', 'sig35', 'crane']
        s = slip('2026-105', 'maria.santos', items, borrowed=at(2, 8), expected=at(-2, 17),
                 purpose='Feature story: a day at the Butuan public market.')
        log('maria.santos', 'borrow', items, s, at(2, 8))
        log('maria.santos', 'slip_confirmed', items, s, at(2, 9))

        items = ['h5']
        s = slip('2026-106', 'liza.villanueva', items, borrowed=at(1, 10), expected=at(-1, 17),
                 purpose='Podcast pilot recording.')
        log('liza.villanueva', 'borrow', items, s, at(1, 10))
        log('liza.villanueva', 'slip_confirmed', items, s, at(1, 11))

        # ---- Currently out: overdue ------------------------------------------
        items = ['rs3', 'go2']
        s = slip('2026-107', 'juan.delacruz', items, borrowed=at(6, 9), expected=at(2, 17),
                 purpose='Campus documentary shoot.')
        log('juan.delacruz', 'borrow', items, s, at(6, 9))
        log('juan.delacruz', 'slip_confirmed', items, s, at(6, 10))

        # ---- Waiting for approval ---------------------------------------------
        items = ['r6']
        s = slip('2026-108', 'paolo.mendoza', items, borrowed=at(0, 8), expected=at(-3, 17),
                 purpose='Volleyball tournament coverage.', signatures=0)
        log('paolo.mendoza', 'borrow', items, s, at(0, 8))

        items = ['sl60', 'tri']
        s = slip('2026-109', 'ana.reyes', items, borrowed=at(0, 9), expected=at(-2, 17),
                 purpose='Editorial board video message.', signatures=2)
        log('ana.reyes', 'borrow', items, s, at(0, 9))

        # ---- Returned, waiting for the manager to confirm ----------------------
        items = ['vmp']
        s = slip('2026-110', 'liza.villanueva', items, borrowed=at(4, 9), expected=at(1, 17),
                 returned_at=at(0, 8), purpose='Voice-over recording for the layout preview.',
                 state='for_return')
        log('liza.villanueva', 'borrow', items, s, at(4, 9))
        log('liza.villanueva', 'slip_confirmed', items, s, at(4, 10))
        log('liza.villanueva', 'for_return', items, s, at(0, 8))

        # ---- Declined ----------------------------------------------------------
        items = ['a120']
        s = slip('2026-111', 'paolo.mendoza', items, borrowed=at(5, 14), expected=at(3, 17),
                 purpose='Personal photoshoot.', signatures=1, state='declined')
        log('paolo.mendoza', 'borrow', items, s, at(5, 14))
        log('paolo.mendoza', 'declined', items, s, at(5, 15))

        self.stdout.write(self.style.SUCCESS(
            f'Seeded {Gear.objects.filter(property_number__startswith="TGP-").count()} gear items, '
            f'{len(BORROWERS)} borrowers, {Slip.objects.count()} slips and {Log.objects.count()} log entries.'
        ))
