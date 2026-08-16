"""
Bulk Data Creation Script
Run: python bulk_data.py
"""

import os
import sys
import django

# Setup Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'placement_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from questions.models import Topic, Question
from tests.models import Test, TestQuestion

User = get_user_model()

def create_bulk_data():
    print("="*60)
    print("📚 BULK DATA CREATION STARTED")
    print("="*60)

    admin_user = User.objects.filter(is_superuser=True).first()
    if not admin_user:
        print("❌ No admin user found! Please create a superuser first.")
        print("   Run: python manage.py createsuperuser")
        return

    print(f"✅ Admin user found: {admin_user.username}")

    topics_data = [
        {'name': 'Aptitude', 'description': 'Quantitative and logical reasoning'},
        {'name': 'Python', 'description': 'Python programming language fundamentals'},
        {'name': 'DBMS', 'description': 'Database Management Systems'},
        {'name': 'Java', 'description': 'Java programming language fundamentals'},
        {'name': 'Web Technologies', 'description': 'HTML, CSS, JavaScript, and web frameworks'},
        {'name': 'Networking', 'description': 'Computer Networks and protocols'},
        {'name': 'Operating Systems', 'description': 'OS concepts, processes, memory management'},
        {'name': 'Data Structures', 'description': 'Arrays, Linked Lists, Trees, Graphs, etc.'},
    ]

    questions_data = {
        'Aptitude': {
            'easy': [
                {'text': 'What is 15 + 27?', 'options': ['32', '42', '52', '62'], 'correct': '42'},
                {'text': 'What is the square root of 144?', 'options': ['10', '11', '12', '13'], 'correct': '12'},
                {'text': 'What is 20% of 500?', 'options': ['50', '100', '150', '200'], 'correct': '100'},
                {'text': 'What is the next number: 2, 4, 6, 8, ?', 'options': ['9', '10', '11', '12'], 'correct': '10'},
            ],
            'medium': [
                {'text': 'If 2x + 3 = 11, what is x?', 'options': ['3', '4', '5', '6'], 'correct': '4'},
                {'text': 'What is the average of 10, 20, 30, 40?', 'options': ['20', '25', '30', '35'], 'correct': '25'},
                {'text': 'What is the area of a circle with radius 7 cm?', 'options': ['49π', '14π', '21π', '35π'], 'correct': '49π'},
            ],
            'hard': [
                {'text': 'If log₂(8) = x, what is x?', 'options': ['2', '3', '4', '8'], 'correct': '3'},
                {'text': 'What is the derivative of x²?', 'options': ['x', '2x', 'x²', '2'], 'correct': '2x'},
                {'text': 'What is the probability of getting heads in 3 coin tosses?', 'options': ['1/2', '1/4', '1/8', '3/8'], 'correct': '1/8'},
            ]
        },
        'Python': {
            'easy': [
                {'text': 'What is the output of print(2**3)?', 'options': ['6', '8', '9', '12'], 'correct': '8'},
                {'text': 'Which of these is a valid Python data type?', 'options': ['int', 'float', 'str', 'All of the above'], 'correct': 'All of the above'},
                {'text': 'What is used to define a function in Python?', 'options': ['function', 'def', 'define', 'func'], 'correct': 'def'},
                {'text': 'Which keyword is used for loops in Python?', 'options': ['for', 'while', 'Both', 'loop'], 'correct': 'Both'},
            ],
            'medium': [
                {'text': 'What is the output of [1,2,3] + [4,5,6]?', 'options': ['[1,2,3,4,5,6]', '[5,7,9]', 'Error', 'None'], 'correct': '[1,2,3,4,5,6]'},
                {'text': 'What does the len() function do?', 'options': ['Returns length', 'Returns memory', 'Returns type', 'None'], 'correct': 'Returns length'},
                {'text': 'Which is used to handle exceptions?', 'options': ['try-except', 'if-else', 'for-while', 'None'], 'correct': 'try-except'},
            ],
            'hard': [
                {'text': 'What is the output of list(range(5))?', 'options': ['[0,1,2,3,4]', '[1,2,3,4,5]', '[0,1,2,3,4,5]', 'Error'], 'correct': '[0,1,2,3,4]'},
                {'text': 'What is a lambda function?', 'options': ['Anonymous function', 'Named function', 'Class', 'None'], 'correct': 'Anonymous function'},
                {'text': 'What does the yield keyword do?', 'options': ['Returns value', 'Generates iterator', 'Ends function', 'None'], 'correct': 'Generates iterator'},
            ]
        },
        'DBMS': {
            'easy': [
                {'text': 'What does DBMS stand for?', 'options': ['Database Management System', 'Data Base Management System', 'Both', 'None'], 'correct': 'Database Management System'},
                {'text': 'Which language is used to query databases?', 'options': ['SQL', 'Python', 'Java', 'C++'], 'correct': 'SQL'},
                {'text': 'What is a primary key?', 'options': ['Unique identifier', 'Foreign key', 'Index', 'None'], 'correct': 'Unique identifier'},
                {'text': 'Which command is used to SELECT data?', 'options': ['SELECT', 'GET', 'FETCH', 'RETRIEVE'], 'correct': 'SELECT'},
            ],
            'medium': [
                {'text': 'What is normalization?', 'options': ['Organizing data', 'Deleting data', 'Creating tables', 'None'], 'correct': 'Organizing data'},
                {'text': 'What is a JOIN in SQL?', 'options': ['Combines tables', 'Deletes tables', 'Creates tables', 'None'], 'correct': 'Combines tables'},
                {'text': 'What is ACID in databases?', 'options': ['Atomicity, Consistency', 'Atomicity, Consistency, Isolation, Durability', 'All, Create, Insert, Delete', 'None'], 'correct': 'Atomicity, Consistency, Isolation, Durability'},
            ],
            'hard': [
                {'text': 'What is the difference between DELETE and TRUNCATE?', 'options': ['DELETE removes rows, TRUNCATE removes all', 'Both same', 'TRUNCATE is faster', 'All of the above'], 'correct': 'All of the above'},
                {'text': 'What is a deadlock?', 'options': ['Two transactions waiting', 'Transaction failed', 'Connection lost', 'None'], 'correct': 'Two transactions waiting'},
                {'text': 'What is the purpose of indexing?', 'options': ['Speed up queries', 'Slow down queries', 'Delete data', 'None'], 'correct': 'Speed up queries'},
            ]
        },
        'Java': {
            'easy': [
                {'text': 'What is the entry point of a Java program?', 'options': ['main()', 'start()', 'run()', 'init()'], 'correct': 'main()'},
                {'text': 'Which keyword is used to create an object?', 'options': ['new', 'create', 'object', 'instance'], 'correct': 'new'},
                {'text': 'What is a constructor?', 'options': ['Initializes objects', 'Deletes objects', 'Creates classes', 'None'], 'correct': 'Initializes objects'},
                {'text': 'Which is not a primitive type in Java?', 'options': ['int', 'float', 'String', 'double'], 'correct': 'String'},
            ],
            'medium': [
                {'text': 'What is inheritance?', 'options': ['Class inherits properties', 'Method overloading', 'Encapsulation', 'None'], 'correct': 'Class inherits properties'},
                {'text': 'What is polymorphism?', 'options': ['Many forms', 'Single form', 'No form', 'None'], 'correct': 'Many forms'},
                {'text': 'What is an interface?', 'options': ['Abstract class', 'Concrete class', 'Method', 'None'], 'correct': 'Abstract class'},
            ],
            'hard': [
                {'text': 'What is the difference between abstract class and interface?', 'options': ['Abstract class has methods, interface has only declarations', 'Both same', 'Interface has methods', 'None'], 'correct': 'Abstract class has methods, interface has only declarations'},
                {'text': 'What is garbage collection?', 'options': ['Automatic memory management', 'Manual memory management', 'No memory management', 'None'], 'correct': 'Automatic memory management'},
                {'text': 'What is a thread?', 'options': ['Lightweight process', 'Heavy process', 'Program', 'None'], 'correct': 'Lightweight process'},
            ]
        },
        'Web Technologies': {
            'easy': [
                {'text': 'What does HTML stand for?', 'options': ['Hyper Text Markup Language', 'High Text Markup Language', 'Hyper Transfer Markup Language', 'None'], 'correct': 'Hyper Text Markup Language'},
                {'text': 'What is CSS used for?', 'options': ['Styling web pages', 'Programming', 'Database', 'None'], 'correct': 'Styling web pages'},
                {'text': 'Which tag is used for links in HTML?', 'options': ['<a>', '<link>', '<href>', '<url>'], 'correct': '<a>'},
                {'text': 'What is JavaScript?', 'options': ['Programming language', 'Styling language', 'Database language', 'None'], 'correct': 'Programming language'},
            ],
            'medium': [
                {'text': 'What is the DOM?', 'options': ['Document Object Model', 'Data Object Model', 'Document Oriented Model', 'None'], 'correct': 'Document Object Model'},
                {'text': 'What is AJAX?', 'options': ['Asynchronous JavaScript and XML', 'Asynchronous Java and XML', 'Advanced JavaScript', 'None'], 'correct': 'Asynchronous JavaScript and XML'},
                {'text': 'What is a responsive design?', 'options': ['Adapts to screen size', 'Fixed size', 'Large size', 'None'], 'correct': 'Adapts to screen size'},
            ],
            'hard': [
                {'text': 'What is a Single Page Application?', 'options': ['One HTML page', 'Multiple pages', 'No pages', 'None'], 'correct': 'One HTML page'},
                {'text': 'What is the difference between var and let?', 'options': ['Scope difference', 'No difference', 'var is older', 'let is older'], 'correct': 'Scope difference'},
                {'text': 'What is a web service?', 'options': ['Service over web', 'Database service', 'File service', 'None'], 'correct': 'Service over web'},
            ]
        },
        'Networking': {
            'easy': [
                {'text': 'What does IP stand for?', 'options': ['Internet Protocol', 'Internal Protocol', 'Internet Program', 'None'], 'correct': 'Internet Protocol'},
                {'text': 'What is the full form of DNS?', 'options': ['Domain Name System', 'Data Name System', 'Domain Network System', 'None'], 'correct': 'Domain Name System'},
                {'text': 'What is a router?', 'options': ['Network device', 'Storage device', 'Input device', 'None'], 'correct': 'Network device'},
                {'text': 'What is HTTP used for?', 'options': ['Web communication', 'File transfer', 'Email', 'None'], 'correct': 'Web communication'},
            ],
            'medium': [
                {'text': 'What is the OSI model?', 'options': ['Reference model', 'Database model', 'Network model', 'None'], 'correct': 'Reference model'},
                {'text': 'What is a firewall?', 'options': ['Network security', 'Antivirus', 'Browser', 'None'], 'correct': 'Network security'},
                {'text': 'What is TCP/IP?', 'options': ['Protocol suite', 'Programming language', 'Database', 'None'], 'correct': 'Protocol suite'},
            ],
            'hard': [
                {'text': 'What is the difference between TCP and UDP?', 'options': ['TCP is connection-oriented, UDP is connectionless', 'Both are same', 'UDP is connection-oriented', 'None'], 'correct': 'TCP is connection-oriented, UDP is connectionless'},
                {'text': 'What is a subnet mask?', 'options': ['Network addressing', 'Data encryption', 'File transfer', 'None'], 'correct': 'Network addressing'},
                {'text': 'What is the purpose of ARP?', 'options': ['IP to MAC address mapping', 'MAC to IP mapping', 'Domain to IP mapping', 'None'], 'correct': 'IP to MAC address mapping'},
            ]
        },
        'Operating Systems': {
            'easy': [
                {'text': 'What is an OS?', 'options': ['System software', 'Application software', 'Utility software', 'None'], 'correct': 'System software'},
                {'text': 'What is a process?', 'options': ['Running program', 'Stopped program', 'Compiled program', 'None'], 'correct': 'Running program'},
                {'text': 'What is memory management?', 'options': ['Managing RAM', 'Managing storage', 'Managing CPU', 'None'], 'correct': 'Managing RAM'},
                {'text': 'What is a file system?', 'options': ['Organizes files', 'Deletes files', 'Creates files', 'None'], 'correct': 'Organizes files'},
            ],
            'medium': [
                {'text': 'What is a thread?', 'options': ['Lightweight process', 'Heavy process', 'Program', 'None'], 'correct': 'Lightweight process'},
                {'text': 'What is scheduling?', 'options': ['Process management', 'Memory management', 'File management', 'None'], 'correct': 'Process management'},
                {'text': 'What is a deadlock?', 'options': ['Processes waiting', 'Processes running', 'Processes stopped', 'None'], 'correct': 'Processes waiting'},
            ],
            'hard': [
                {'text': 'What is virtual memory?', 'options': ['Using disk as RAM', 'Using RAM as disk', 'Using cache', 'None'], 'correct': 'Using disk as RAM'},
                {'text': 'What is the difference between paging and segmentation?', 'options': ['Paging uses fixed size, segmentation uses variable size', 'Both same', 'Segmentation uses fixed size', 'None'], 'correct': 'Paging uses fixed size, segmentation uses variable size'},
                {'text': 'What is a kernel?', 'options': ['Core of OS', 'User interface', 'Application', 'None'], 'correct': 'Core of OS'},
            ]
        },
        'Data Structures': {
            'easy': [
                {'text': 'What is an array?', 'options': ['Collection of elements', 'Single element', 'Class', 'None'], 'correct': 'Collection of elements'},
                {'text': 'What is a linked list?', 'options': ['Linear data structure', 'Non-linear data structure', 'Tree', 'None'], 'correct': 'Linear data structure'},
                {'text': 'What is a stack?', 'options': ['LIFO', 'FIFO', 'FILO', 'None'], 'correct': 'LIFO'},
                {'text': 'What is a queue?', 'options': ['FIFO', 'LIFO', 'FILO', 'None'], 'correct': 'FIFO'},
            ],
            'medium': [
                {'text': 'What is a tree?', 'options': ['Non-linear data structure', 'Linear data structure', 'Array', 'None'], 'correct': 'Non-linear data structure'},
                {'text': 'What is a binary tree?', 'options': ['Each node has at most 2 children', 'Each node has 2 children', 'Each node has 1 child', 'None'], 'correct': 'Each node has at most 2 children'},
                {'text': 'What is a graph?', 'options': ['Nodes and edges', 'Nodes only', 'Edges only', 'None'], 'correct': 'Nodes and edges'},
            ],
            'hard': [
                {'text': 'What is the time complexity of binary search?', 'options': ['O(log n)', 'O(n)', 'O(n log n)', 'O(1)'], 'correct': 'O(log n)'},
                {'text': 'What is the difference between BFS and DFS?', 'options': ['BFS uses queue, DFS uses stack', 'Both use queue', 'Both use stack', 'None'], 'correct': 'BFS uses queue, DFS uses stack'},
                {'text': 'What is a hash table?', 'options': ['Key-value storage', 'Array storage', 'Linked list', 'None'], 'correct': 'Key-value storage'},
            ]
        }
    }

    print("\n" + "="*60)
    print("📚 CREATING TOPICS...")
    print("="*60)

    created_topics = {}
    for topic_data in topics_data:
        topic, created = Topic.objects.get_or_create(
            name=topic_data['name'],
            defaults={'description': topic_data['description']}
        )
        created_topics[topic_data['name']] = topic
        print(f"✅ {'Created' if created else 'Already exists'}: {topic.name}")

    print(f"\n📊 Total Topics: {Topic.objects.count()}")

    print("\n" + "="*60)
    print("📝 CREATING QUESTIONS...")
    print("="*60)

    total_questions_created = 0

    for topic_name, difficulty_data in questions_data.items():
        topic = created_topics.get(topic_name)
        if not topic:
            print(f"❌ Topic '{topic_name}' not found!")
            continue

        print(f"\n--- {topic_name} ({topic.questions.count()} existing questions) ---")

        for difficulty, questions in difficulty_data.items():
            diff_map = {'easy': 'EASY', 'medium': 'MEDIUM', 'hard': 'HARD'}
            difficulty_level = diff_map.get(difficulty, 'MEDIUM')

            for q_data in questions:
                existing_q = Question.objects.filter(
                    question_text=q_data['text'],
                    topic=topic
                ).first()

                if existing_q:
                    print(f"⏭️ Skipping (exists): {q_data['text'][:40]}...")
                    continue

                question = Question.objects.create(
                    question_text=q_data['text'],
                    question_type='MCQ',
                    topic=topic,
                    difficulty=difficulty_level,
                    option_a=q_data['options'][0],
                    option_b=q_data['options'][1],
                    option_c=q_data['options'][2],
                    option_d=q_data['options'][3],
                    correct_answer=q_data['correct'],
                    created_by=admin_user
                )
                total_questions_created += 1
                print(f"✅ Created [{difficulty}]: {q_data['text'][:50]}...")

    print(f"\n📊 Total Questions Created: {total_questions_created}")
    print(f"📊 Total Questions in DB: {Question.objects.count()}")

    print("\n" + "="*60)
    print("📋 CREATING TESTS...")
    print("="*60)

    total_tests_created = 0

    for topic_name in questions_data.keys():
        topic = created_topics.get(topic_name)
        if not topic:
            continue

        topic_questions = Question.objects.filter(topic=topic)
        if not topic_questions.exists():
            print(f"❌ No questions found for {topic_name}!")
            continue

        test_name = f"{topic_name} Assessment Test"

        existing_test = Test.objects.filter(name=test_name).first()
        if existing_test:
            print(f"⏭️ Test already exists: {test_name} (ID: {existing_test.id})")
            continue

        test = Test.objects.create(
            name=test_name,
            description=f"Test your {topic_name} knowledge with 10 questions (4 Easy + 3 Medium + 3 Hard)",
            test_type='APTITUDE',
            time_limit_minutes=15,
            passing_score=50,
            is_published=True,
            is_active=True,
            created_by=admin_user
        )
        total_tests_created += 1
        print(f"✅ Created Test: {test.name} (ID: {test.id})")

        easy_questions = topic_questions.filter(difficulty='EASY')[:4]
        medium_questions = topic_questions.filter(difficulty='MEDIUM')[:3]
        hard_questions = topic_questions.filter(difficulty='HARD')[:3]

        all_selected = list(easy_questions) + list(medium_questions) + list(hard_questions)

        for i, question in enumerate(all_selected[:10], 1):
            TestQuestion.objects.create(
                test=test,
                question=question,
                order=i,
                marks=1
            )
            print(f"   Added Q{i}: {question.question_text[:40]}... ({question.get_difficulty_display()})")

        print(f"   ✅ Total questions in test: {test.test_questions.count()}")

    print(f"\n📊 Total Tests Created: {total_tests_created}")
    print(f"📊 Total Tests in DB: {Test.objects.count()}")

    print("\n" + "="*60)
    print("🎉 BULK DATA CREATION COMPLETE!")
    print("="*60)
    print(f"📚 Topics: {Topic.objects.count()}")
    print(f"📝 Questions: {Question.objects.count()}")
    print(f"📋 Tests: {Test.objects.count()}")
    print("="*60)
    print("\n✅ You can now login as a student and see the tests!")

if __name__ == '__main__':
    create_bulk_data()