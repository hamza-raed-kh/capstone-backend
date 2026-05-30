from datetime import date, timedelta
from django.core.management.base import BaseCommand
from accounts.models import User, UserInterest, UserFollower, UserBlock
from topics.models import Topic
from events.models import (
    EventType, Event, EventTopic, EventEditRequest,
    EventInvitation, FAQQuestion,
)
from teams.models import Team, TeamParticipant
from submissions.models import (
    TextQuestion, NumericQuestion, MultipleChoiceQuestion,
    Choice, TextAnswer, NumericAnswer, ChoiceAnswer,
)
from notifications.models import Notification, NotificationRecipient
from chat.models import Channel, Message


class Command(BaseCommand):
    help = "Seed the database with sample data"

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            help="Clear existing data and re-seed from scratch",
        )

    def handle(self, *args, **options):
        if options["force"]:
            self.stdout.write("Clearing existing data...")
            self._clear_data()
            self.stdout.write("Re-seeding...")
        elif self._has_data():
            self.stdout.write(self.style.WARNING(
                "Data already exists. Use --force to re-seed."
            ))
            return

        self._load_or_create_users()
        self._load_or_create_topics()
        self._load_or_create_event_types()
        self._load_or_create_events()
        self._load_or_create_follows()
        self._load_or_create_blocks()
        self._load_or_create_event_invitations()
        self._load_or_create_edit_requests()
        self._load_or_create_teams()
        self._load_or_create_submission_questions()
        self._load_or_create_submission_answers()
        self._load_or_create_faqs()
        self._load_or_create_notifications()
        self._load_or_create_chat()
        self.stdout.write(self.style.SUCCESS("Done seeding."))

    def _has_data(self):
        return (
            User.objects.filter(is_superuser=True).exists()
            and Topic.objects.exists()
        )

    def _clear_data(self):
        Channel.objects.all().delete()
        NotificationRecipient.objects.all().delete()
        Notification.objects.all().delete()
        ChoiceAnswer.objects.all().delete()
        NumericAnswer.objects.all().delete()
        TextAnswer.objects.all().delete()
        Choice.objects.all().delete()
        MultipleChoiceQuestion.objects.all().delete()
        NumericQuestion.objects.all().delete()
        TextQuestion.objects.all().delete()
        TeamParticipant.objects.all().delete()
        Team.objects.all().delete()
        EventEditRequest.objects.all().delete()
        EventInvitation.objects.all().delete()
        FAQQuestion.objects.all().delete()
        EventTopic.objects.all().delete()
        Event.objects.all().delete()
        EventType.objects.all().delete()
        UserBlock.objects.all().delete()
        UserFollower.objects.all().delete()
        UserInterest.objects.all().delete()
        Topic.objects.all().delete()
        Message.objects.all().delete()
        User.objects.all().delete()

    def _load_or_create_users(self):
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
        self.dave = User.objects.create_user(
            email="dave@test.com",
            password="password123",
            first_name="Dave",
            last_name="Brown",
            bio="Mobile developer and cybersecurity enthusiast.",
            date_of_birth=date(1995, 6, 15),
            gender="male",
        )
        self.eve = User.objects.create_user(
            email="eve@test.com",
            password="password123",
            first_name="Eve",
            last_name="Davis",
            bio="AI researcher and open source contributor.",
            date_of_birth=date(1998, 3, 22),
            gender="female",
        )
        self.staff = User.objects.create_user(
            email="staff@test.com",
            password="password123",
            first_name="Staff",
            last_name="Member",
            bio="Staff member who manages content and reviews edit requests.",
            is_staff=True,
        )
        self.users = [self.admin, self.alice, self.bob, self.carol, self.dave, self.eve, self.staff]
        self.stdout.write(f"Created {len(self.users)} users.")

    def _load_or_create_topics(self):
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
            ("Internet of Things", "iot"),
            ("Open Source", "open-source"),
        ]
        for name, slug in names:
            Topic.objects.create(name=name, slug=slug)

        UserInterest.objects.create(user=self.alice, topic=Topic.objects.get(slug="ai"))
        UserInterest.objects.create(user=self.alice, topic=Topic.objects.get(slug="web-dev"))
        UserInterest.objects.create(user=self.bob, topic=Topic.objects.get(slug="data-science"))
        UserInterest.objects.create(user=self.bob, topic=Topic.objects.get(slug="cloud"))
        UserInterest.objects.create(user=self.carol, topic=Topic.objects.get(slug="ui-ux"))
        UserInterest.objects.create(user=self.carol, topic=Topic.objects.get(slug="web-dev"))
        UserInterest.objects.create(user=self.dave, topic=Topic.objects.get(slug="mobile"))
        UserInterest.objects.create(user=self.dave, topic=Topic.objects.get(slug="cybersecurity"))
        UserInterest.objects.create(user=self.eve, topic=Topic.objects.get(slug="ai"))
        UserInterest.objects.create(user=self.eve, topic=Topic.objects.get(slug="open-source"))
        self.stdout.write(f"Created {len(names)} topics with interests.")

    def _load_or_create_event_types(self):
        for name, slug in [
            ("Hackathon", "hackathon"),
            ("Competition", "competition"),
            ("Challenge", "challenge"),
            ("Tournament", "tournament"),
            ("Workshop", "workshop"),
        ]:
            EventType.objects.create(name=name, slug=slug)
        self.stdout.write("Created 5 event types.")

    def _load_or_create_events(self):
        ai_topic = Topic.objects.get(slug="ai")
        web_topic = Topic.objects.get(slug="web-dev")
        data_topic = Topic.objects.get(slug="data-science")
        ui_topic = Topic.objects.get(slug="ui-ux")
        mobile_topic = Topic.objects.get(slug="mobile")
        security_topic = Topic.objects.get(slug="cybersecurity")
        hackathon_type = EventType.objects.get(slug="hackathon")

        today = date.today()

        e1 = Event.objects.create(
            organizer=self.alice,
            title="AI Innovation Hackathon",
            event_type=hackathon_type,
            status=Event.Status.OPEN,
            visibility=Event.Visibility.PUBLIC,
            reward="$10,000 in prizes",
            capacity=100,
            team_size_min=2,
            team_size_max=4,
            location="San Francisco, CA",
            description=(
                "Build AI-powered applications that solve real-world problems. "
                "Open to all skill levels. Mentors and workshops available throughout."
            ),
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
            description=(
                "A data science competition focused on predictive modeling. "
                "Work with real-world datasets and compete for cash prizes."
            ),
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
            description=(
                "Build decentralized applications on the blockchain. "
                "Learn Solidity, integrate with smart contracts, and innovate in DeFi."
            ),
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
            description=(
                "A 48-hour design sprint to create accessible and beautiful user interfaces. "
                "Judged by industry professionals from top tech companies."
            ),
            start_date=today + timedelta(days=7),
            end_date=today + timedelta(days=9),
        )
        EventTopic.objects.create(event=e4, topic=ui_topic)

        e5 = Event.objects.create(
            organizer=self.dave,
            title="Mobile App Showdown",
            event_type=EventType.objects.get(slug="competition"),
            status=Event.Status.OPEN,
            reward="$3,000 + feature on our blog",
            capacity=40,
            team_size_min=1,
            team_size_max=3,
            location="Austin, TX",
            description=(
                "Build a mobile application that demonstrates creativity and technical skill. "
                "iOS, Android, or cross-platform — all welcome."
            ),
            start_date=today + timedelta(days=21),
            end_date=today + timedelta(days=23),
        )
        EventTopic.objects.create(event=e5, topic=mobile_topic)

        e6 = Event.objects.create(
            organizer=self.alice,
            title="CTF Bootcamp",
            event_type=EventType.objects.get(slug="workshop"),
            status=Event.Status.CLOSED,
            reward="Certificates of completion",
            capacity=60,
            team_size_min=1,
            team_size_max=3,
            location="Virtual",
            description=(
                "A Capture The Flag workshop for beginners. "
                "Learn penetration testing, cryptography, and web security fundamentals."
            ),
            start_date=today - timedelta(days=10),
            end_date=today - timedelta(days=8),
        )
        EventTopic.objects.create(event=e6, topic=security_topic)

        e7 = Event.objects.create(
            organizer=self.eve,
            title="Open Source Sprint",
            event_type=EventType.objects.get(slug="challenge"),
            status=Event.Status.PENDING,
            reward="Contributor swag pack",
            capacity=20,
            team_size_min=1,
            team_size_max=2,
            location="Remote",
            description=(
                "Contribute to open source projects over a weekend. "
                "Mentors from major open source communities will guide participants."
            ),
            start_date=today + timedelta(days=45),
            end_date=today + timedelta(days=47),
        )
        EventTopic.objects.create(event=e7, topic=Topic.objects.get(slug="open-source"))

        self.events = [e1, e2, e3, e4, e5, e6, e7]
        self.stdout.write(f"Created {len(self.events)} events.")

    def _load_or_create_follows(self):
        UserFollower.objects.create(followed=self.alice, follower=self.bob)
        UserFollower.objects.create(followed=self.alice, follower=self.carol)
        UserFollower.objects.create(followed=self.alice, follower=self.dave)
        UserFollower.objects.create(followed=self.bob, follower=self.alice)
        UserFollower.objects.create(followed=self.carol, follower=self.alice)
        UserFollower.objects.create(followed=self.dave, follower=self.eve)
        UserFollower.objects.create(followed=self.eve, follower=self.bob)
        self.stdout.write("Created 7 follow relationships.")

    def _load_or_create_blocks(self):
        UserBlock.objects.create(blocker=self.dave, blocked=self.bob)
        self.stdout.write("Created 1 block relationship.")

    def _load_or_create_event_invitations(self):
        e1 = self.events[0]
        EventInvitation.objects.create(
            event=e1, user=self.dave, status=EventInvitation.Status.PENDING,
        )
        EventInvitation.objects.create(
            event=e1, user=self.eve, status=EventInvitation.Status.ACCEPTED,
        )
        e4 = self.events[3]
        EventInvitation.objects.create(
            event=e4, user=self.alice, status=EventInvitation.Status.DECLINED,
        )
        self.stdout.write("Created 3 event invitations.")

    def _load_or_create_edit_requests(self):
        e2 = self.events[1]
        EventEditRequest.objects.create(
            event=e2,
            requested_by=self.alice,
            title="Updated Prize Pool",
            description="The prize pool has been increased to $7,500.",
            request_status=EventEditRequest.RequestStatus.PENDING,
        )
        e4 = self.events[3]
        EventEditRequest.objects.create(
            event=e4,
            requested_by=self.carol,
            title="Extended Deadline",
            description="Requesting a 2-day extension due to high demand.",
            start_date=date.today() + timedelta(days=9),
            end_date=date.today() + timedelta(days=11),
            request_status=EventEditRequest.RequestStatus.APPROVED,
            admin_comment="Extension approved. Good luck to all participants!",
        )
        self.stdout.write("Created 2 edit requests.")

    def _load_or_create_teams(self):
        e1 = self.events[0]
        e2 = self.events[1]

        t1 = Team.objects.create(
            event=e1, name="AI Wizards", status=Team.Status.ACCEPTED, ranking=1,
        )
        TeamParticipant.objects.create(
            team=t1, user=self.alice, status=TeamParticipant.Status.ACCEPTED, leader=True,
        )
        TeamParticipant.objects.create(
            team=t1, user=self.bob, status=TeamParticipant.Status.ACCEPTED,
        )

        t2 = Team.objects.create(
            event=e1, name="Code Crafters", status=Team.Status.ACCEPTED, ranking=2,
        )
        TeamParticipant.objects.create(
            team=t2, user=self.carol, status=TeamParticipant.Status.ACCEPTED, leader=True,
        )
        TeamParticipant.objects.create(
            team=t2, user=self.dave, status=TeamParticipant.Status.PENDING,
        )

        t3 = Team.objects.create(
            event=e2, name="Data Detectives", status=Team.Status.ACCEPTED, ranking=1,
        )
        TeamParticipant.objects.create(
            team=t3, user=self.bob, status=TeamParticipant.Status.ACCEPTED, leader=True,
        )
        TeamParticipant.objects.create(
            team=t3, user=self.alice, status=TeamParticipant.Status.PENDING,
        )

        t4 = Team.objects.create(
            event=e2, name="Number Crunchers", status=Team.Status.PENDING, ranking=0,
        )
        TeamParticipant.objects.create(
            team=t4, user=self.eve, status=TeamParticipant.Status.ACCEPTED, leader=True,
        )

        e6 = self.events[5]
        t5 = Team.objects.create(
            event=e6, name="Security Ninjas", status=Team.Status.ACCEPTED, ranking=1,
        )
        TeamParticipant.objects.create(
            team=t5, user=self.bob, status=TeamParticipant.Status.ACCEPTED, leader=True,
        )
        t6 = Team.objects.create(
            event=e6, name="Crypto Defenders", status=Team.Status.ACCEPTED, ranking=2,
        )
        TeamParticipant.objects.create(
            team=t6, user=self.carol, status=TeamParticipant.Status.ACCEPTED, leader=True,
        )
        t7 = Team.objects.create(
            event=e6, name="Packet Wizards", status=Team.Status.ACCEPTED, ranking=3,
        )
        TeamParticipant.objects.create(
            team=t7, user=self.dave, status=TeamParticipant.Status.ACCEPTED, leader=True,
        )

        self.teams = [t1, t2, t3, t4, t5, t6, t7]
        self.stdout.write(f"Created {len(self.teams)} teams.")

    def _load_or_create_submission_questions(self):
        e1 = self.events[0]
        e2 = self.events[1]
        e4 = self.events[3]

        tq1 = TextQuestion.objects.create(
            event=e1, content="Describe your project idea in detail.",
            required=True, position=1,
        )
        TextQuestion.objects.create(
            event=e1, content="What tech stack will you use?",
            required=False, position=2,
        )
        TextQuestion.objects.create(
            event=e2, content="Explain your data preprocessing approach.",
            required=True, position=1,
        )

        nq1 = NumericQuestion.objects.create(
            event=e1, content="How many team members do you have?",
            required=True, position=3, min=1, max=10,
        )
        NumericQuestion.objects.create(
            event=e2, content="What is your expected accuracy (%)?",
            required=True, position=2, min=0, max=100, step=5,
        )

        mcq1 = MultipleChoiceQuestion.objects.create(
            event=e1, content="What is your experience level?",
            required=True, position=4, max_choices=1,
        )
        Choice.objects.create(question=mcq1, content="Beginner")
        Choice.objects.create(question=mcq1, content="Intermediate")
        Choice.objects.create(question=mcq1, content="Advanced")

        mcq2 = MultipleChoiceQuestion.objects.create(
            event=e4, content="What design tools do you use?",
            required=False, position=1, min_choices=1, max_choices=4,
        )
        Choice.objects.create(question=mcq2, content="Figma")
        Choice.objects.create(question=mcq2, content="Sketch")
        Choice.objects.create(question=mcq2, content="Adobe XD")
        Choice.objects.create(question=mcq2, content="Pen & Paper")

        self.text_questions = [tq1]
        self.mcq1 = mcq1
        self.nq1 = nq1
        self.stdout.write("Created submission questions.")

    def _load_or_create_submission_answers(self):
        e1 = self.events[0]
        t1 = Team.objects.get(event=e1, name="AI Wizards")

        TextAnswer.objects.create(
            team=t1,
            question=TextQuestion.objects.filter(event=e1).first(),
            answer_text=(
                "We are building an AI-powered code review assistant that integrates "
                "with GitHub. It will use LLMs to suggest improvements and detect bugs."
            ),
        )
        NumericAnswer.objects.create(
            team=t1, question=self.nq1, answer_num=4,
        )
        ChoiceAnswer.objects.create(
            team=t1, choice=self.mcq1.choices.get(content="Advanced"),
        )
        self.stdout.write("Created submission answers.")

    def _load_or_create_faqs(self):
        e1 = self.events[0]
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

        e6 = self.events[5]
        FAQQuestion.objects.create(
            event=e6,
            question_text="Is this for absolute beginners?",
            answer_text="Yes. The bootcamp starts from basics and ramps up gradually.",
            position=1,
        )
        self.stdout.write("Created 4 FAQ entries.")

    def _load_or_create_notifications(self):
        e1 = self.events[0]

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
            link="",
        )
        for user in self.users:
            NotificationRecipient.objects.create(
                notification=n2, recipient=user,
                is_read=(user == self.admin),
            )

        n3 = Notification.objects.create(
            type=Notification.Type.FOLLOW,
            actor=self.bob,
            content="Bob Smith started following you!",
        )
        NotificationRecipient.objects.create(notification=n3, recipient=self.alice)

        n4 = Notification.objects.create(
            type=Notification.Type.EVENT_UPDATE,
            actor=self.carol,
            content=f"New updates available for '{e1.title}'.",
            event=e1,
        )
        for user in self.users:
            if user != self.carol:
                NotificationRecipient.objects.create(notification=n4, recipient=user)

        self.stdout.write("Created 4 notifications.")

    def _load_or_create_chat(self):
        e1 = self.events[0]

        general = Channel.objects.create(
            event=e1,
            name="General",
            visibility=Channel.Visibility.PUBLIC,
            type=Channel.Type.NORMAL,
            access=Channel.Access.ANY_AUTH,
        )
        announcements = Channel.objects.create(
            event=e1,
            name="Announcements",
            visibility=Channel.Visibility.PUBLIC,
            type=Channel.Type.ANNOUNCEMENT,
            access=Channel.Access.ANY_AUTH,
        )

        team1 = Team.objects.get(event=e1, name="AI Wizards")
        team_channel = Channel.objects.create(
            event=e1,
            team=team1,
            name="AI Wizards Chat",
            visibility=Channel.Visibility.PRIVATE,
            type=Channel.Type.NORMAL,
            access=Channel.Access.ANY_AUTH,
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
            channel=general,
            user=self.carol,
            content="Does anyone need team members? I'm a designer looking for devs!",
        )
        Message.objects.create(
            channel=announcements,
            user=self.admin,
            content="Judging criteria have been posted. Check the submissions tab.",
        )
        Message.objects.create(
            channel=team_channel,
            user=self.alice,
            content="Team, let's brainstorm ideas for our AI project.",
        )
        Message.objects.create(
            channel=team_channel,
            user=self.bob,
            content="I was thinking about an automated code review tool. Thoughts?",
        )

        e4 = self.events[3]
        Channel.objects.create(
            event=e4,
            name="General",
            visibility=Channel.Visibility.PUBLIC,
            type=Channel.Type.NORMAL,
            access=Channel.Access.ANY_AUTH,
        )
        Message.objects.create(
            channel=Channel.objects.get(event=e4, name="General"),
            user=self.carol,
            content="Welcome to the UI/UX Design Sprint! Let's create something beautiful.",
        )

        self.stdout.write("Created 4 channels with 7 messages.")
