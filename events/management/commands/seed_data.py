from datetime import date, timedelta
from django.core.management.base import BaseCommand
from accounts.models import User, UserInterest
from topics.models import Topic
from events.models import EventType, Event, EventTopic, FAQQuestion
from teams.models import Team, TeamParticipant
from notifications.models import Notification, NotificationRecipient
from chat.models import Channel, Message


class Command(BaseCommand):
    help = "Seed the database with sample data"

    def handle(self, *args, **options):
        self._load_or_create_users()
        self._load_or_create_topics()
        self._load_or_create_event_types()
        self._load_or_create_events()
        self._load_or_create_teams()
        self._load_or_create_faqs()
        self._load_or_create_notifications()
        self._load_or_create_chat()
        self.stdout.write(self.style.SUCCESS("Done seeding."))

    def _load_or_create_users(self):
        self.admin = User.objects.filter(is_superuser=True).first()
        self.alice = User.objects.filter(email="alice@test.com").first()
        self.bob = User.objects.filter(email="bob@test.com").first()
        self.carol = User.objects.filter(email="carol@test.com").first()
        if self.admin:
            self.stdout.write("Users already exist.")
            return

        self.admin = User.objects.create_superuser(
            email="admin@test.com",
            password="password123",
            first_name="Admin",
            last_name="User",
            bio="Platform administrator.",
        )
        self.alice = User.objects.create_user(
            email="alice@test.com",
            password="password123",
            first_name="Alice",
            last_name="Johnson",
            bio="Full-stack developer and hackathon enthusiast.",
        )
        self.bob = User.objects.create_user(
            email="bob@test.com",
            password="password123",
            first_name="Bob",
            last_name="Smith",
            bio="Data scientist who loves competitions.",
        )
        self.carol = User.objects.create_user(
            email="carol@test.com",
            password="password123",
            first_name="Carol",
            last_name="Williams",
            bio="UI/UX designer exploring the world of hackathons.",
        )
        self.stdout.write("Created 4 users (admin, alice, bob, carol).")

    def _load_or_create_topics(self):
        if Topic.objects.exists():
            self.stdout.write("Topics already exist.")
            return

        names = [
            ("Artificial Intelligence", "ai"),
            ("Web Development", "web-dev"),
            ("UI/UX Design", "ui-ux"),
            ("Mobile Development", "mobile"),
            ("Data Science", "data-science"),
            ("Cybersecurity", "cybersecurity"),
            ("Blockchain", "blockchain"),
            ("Game Development", "game-dev"),
            ("DevOps", "devops"),
            ("Cloud Computing", "cloud"),
        ]
        for name, slug in names:
            Topic.objects.create(name=name, slug=slug)

        UserInterest.objects.create(user=self.alice, topic=Topic.objects.get(slug="ai"))
        UserInterest.objects.create(user=self.alice, topic=Topic.objects.get(slug="web-dev"))
        UserInterest.objects.create(user=self.bob, topic=Topic.objects.get(slug="data-science"))
        UserInterest.objects.create(user=self.carol, topic=Topic.objects.get(slug="ui-ux"))
        self.stdout.write(f"Created {len(names)} topics.")

    def _load_or_create_event_types(self):
        if EventType.objects.exists():
            self.stdout.write("Event types already exist.")
            return

        for name, slug in [
            ("Hackathon", "hackathon"),
            ("Competition", "competition"),
            ("Challenge", "challenge"),
            ("Tournament", "tournament"),
        ]:
            EventType.objects.create(name=name, slug=slug)
        self.stdout.write("Created 4 event types.")

    def _load_or_create_events(self):
        if Event.objects.exists():
            self.stdout.write("Events already exist.")
            return

        ai_topic = Topic.objects.get(slug="ai")
        web_topic = Topic.objects.get(slug="web-dev")
        data_topic = Topic.objects.get(slug="data-science")
        hackathon_type = EventType.objects.get(slug="hackathon")

        today = date.today()
        e1 = Event.objects.create(
            organizer=self.alice,
            title="AI Innovation Hackathon",
            event_type=hackathon_type,
            status=Event.Status.OPEN,
            reward="$10,000 in prizes",
            capacity=100,
            team_size_min=2,
            team_size_max=4,
            location="San Francisco, CA",
            description="Build AI-powered applications that solve real-world problems. "
                        "Open to all skill levels. Mentors and workshops available throughout.",
            start_date=today + timedelta(days=14),
            end_date=today + timedelta(days=16),
        )
        EventTopic.objects.create(event=e1, topic=ai_topic)
        EventTopic.objects.create(event=e1, topic=web_topic)

        e2 = Event.objects.create(
            organizer=self.bob,
            title="Data Science Challenge",
            event_type=EventType.objects.get(slug="challenge"),
            status=Event.Status.OPEN,
            reward="$5,000 prize pool",
            capacity=50,
            team_size_min=1,
            team_size_max=3,
            location="",
            description="A data science competition focused on predictive modeling. "
                        "Work with real-world datasets and compete for cash prizes.",
            start_date=today + timedelta(days=30),
            end_date=today + timedelta(days=32),
        )
        EventTopic.objects.create(event=e2, topic=data_topic)

        e3 = Event.objects.create(
            organizer=self.alice,
            title="Web3 dApp Builder",
            event_type=hackathon_type,
            status=Event.Status.DRAFT,
            reward="TBA",
            capacity=None,
            team_size_min=2,
            team_size_max=4,
            location="Virtual",
            description="Build decentralized applications on the blockchain. "
                        "Learn Solidity, integrate with smart contracts, and innovate in DeFi.",
            start_date=None,
            end_date=None,
        )
        EventTopic.objects.create(event=e3, topic=Topic.objects.get(slug="blockchain"))
        EventTopic.objects.create(event=e3, topic=web_topic)

        e4 = Event.objects.create(
            organizer=self.carol,
            title="UI/UX Design Sprint",
            event_type=EventType.objects.get(slug="competition"),
            status=Event.Status.OPEN,
            reward="Internship opportunity + $2,000",
            capacity=30,
            team_size_min=1,
            team_size_max=2,
            location="New York, NY",
            description="A 48-hour design sprint to create accessible and beautiful user interfaces. "
                        "Judged by industry professionals from top tech companies.",
            start_date=today + timedelta(days=7),
            end_date=today + timedelta(days=9),
        )
        EventTopic.objects.create(event=e4, topic=Topic.objects.get(slug="ui-ux"))

        self.events = [e1, e2, e3, e4]
        self.stdout.write(f"Created {len(self.events)} events.")

    def _load_or_create_teams(self):
        if Team.objects.exists():
            self.stdout.write("Teams already exist.")
            return

        e1 = Event.objects.get(title="AI Innovation Hackathon")
        e2 = Event.objects.get(title="Data Science Challenge")

        t1 = Team.objects.create(
            event=e1, name="AI Wizards", status=Team.Status.ACCEPTED, ranking=1
        )
        TeamParticipant.objects.create(team=t1, user=self.alice, status=TeamParticipant.Status.ACCEPTED, leader=True)
        TeamParticipant.objects.create(team=t1, user=self.bob, status=TeamParticipant.Status.ACCEPTED)

        t2 = Team.objects.create(
            event=e1, name="Code Crafters", status=Team.Status.ACCEPTED, ranking=2
        )
        TeamParticipant.objects.create(team=t2, user=self.carol, status=TeamParticipant.Status.ACCEPTED, leader=True)

        t3 = Team.objects.create(
            event=e2, name="Data Detectives", status=Team.Status.ACCEPTED, ranking=1
        )
        TeamParticipant.objects.create(team=t3, user=self.bob, status=TeamParticipant.Status.ACCEPTED, leader=True)
        TeamParticipant.objects.create(team=t3, user=self.alice, status=TeamParticipant.Status.PENDING)

        self.stdout.write("Created 3 teams.")

    def _load_or_create_faqs(self):
        if FAQQuestion.objects.exists():
            self.stdout.write("FAQs already exist.")
            return

        e1 = Event.objects.get(title="AI Innovation Hackathon")
        FAQQuestion.objects.create(
            event=e1,
            question_text="Who can participate?",
            answer_text="Anyone 18+ with an interest in AI. No prior experience required.",
            position=1,
        )
        FAQQuestion.objects.create(
            event=e1,
            question_text="Do I need a team?",
            answer_text="You can join solo or as a team of 2-4. We'll have team formation sessions.",
            position=2,
        )
        FAQQuestion.objects.create(
            event=e1,
            question_text="What should I bring?",
            answer_text="A laptop, charger, and your creativity. Food and drinks will be provided.",
            position=3,
        )
        self.stdout.write("Created 3 FAQ entries.")

    def _load_or_create_notifications(self):
        if Notification.objects.exists():
            self.stdout.write("Notifications already exist.")
            return

        e1 = Event.objects.get(title="AI Innovation Hackathon")
        n1 = Notification.objects.create(
            type=Notification.Type.EVENT_INVITE,
            actor=self.alice,
            content=f"You've been invited to {e1.title}!",
            event=e1,
        )
        NotificationRecipient.objects.create(notification=n1, recipient=self.bob)
        NotificationRecipient.objects.create(notification=n1, recipient=self.carol)

        n2 = Notification.objects.create(
            type=Notification.Type.SYSTEM,
            actor=self.admin,
            content="Welcome to Capstone! Start exploring competitions.",
        )
        for user in User.objects.all():
            NotificationRecipient.objects.create(notification=n2, recipient=user, is_read=(user == self.admin))
        self.stdout.write("Created 2 notifications.")

    def _load_or_create_chat(self):
        if Channel.objects.exists():
            self.stdout.write("Chat channels already exist.")
            return

        e1 = Event.objects.get(title="AI Innovation Hackathon")
        general = Channel.objects.create(
            event=e1,
            name="General",
            visibility=Channel.Visibility.PUBLIC,
            type=Channel.Type.NORMAL,
        )
        announcements = Channel.objects.create(
            event=e1,
            name="Announcements",
            visibility=Channel.Visibility.PUBLIC,
            type=Channel.Type.ANNOUNCEMENT,
        )

        Message.objects.create(
            channel=general,
            user=self.alice,
            content="Welcome everyone! Excited for the hackathon!",
        )
        Message.objects.create(
            channel=general,
            user=self.bob,
            content="Can't wait to build something awesome!",
        )
        Message.objects.create(
            channel=announcements,
            user=self.admin,
            content="Judging criteria have been posted. Check the submissions tab.",
        )
        self.stdout.write("Created 2 chat channels with 3 messages.")
