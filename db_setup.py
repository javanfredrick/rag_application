import random
import logging
from datetime import datetime, timedelta
from sqlalchemy import create_engine, Column, String, Integer, Date, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from config import DATABASE_URL

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base = declarative_base()


class StudentInfo(Base):
    """Student Information Model"""
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(20), unique=True, index=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, index=True)
    major = Column(String(100), nullable=False)
    gpa = Column(Float, nullable=False)
    enrollment_date = Column(Date, nullable=False)
    graduation_date = Column(Date, nullable=True)
    phone = Column(String(20), nullable=True)
    address = Column(String(200), nullable=True)
    city = Column(String(50), nullable=True)
    state = Column(String(50), nullable=True)
    zip_code = Column(String(10), nullable=True)
    date_of_birth = Column(Date, nullable=True)
    nationality = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# Sample data for random generation
FIRST_NAMES = [
    "James", "Mary", "Robert", "Patricia", "Michael", "Jennifer", "William", "Linda",
    "David", "Barbara", "Richard", "Elizabeth", "Joseph", "Susan", "Thomas", "Jessica",
    "Christopher", "Sarah", "Daniel", "Karen", "Matthew", "Nancy", "Anthony", "Betty",
    "Mark", "Margaret", "Donald", "Sandra", "Steven", "Ashley", "Paul", "Kimberly",
    "Andrew", "Emily", "Joshua", "Donna", "Kenneth", "Michelle", "Kevin", "Dorothy",
    "Brian", "Carol", "George", "Amanda", "Edward", "Melissa", "Ronald", "Deborah",
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
    "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
    "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Young",
    "Allen", "King", "Wright", "Scott", "Torres", "Peterson", "Phillips", "Campbell",
    "Parker", "Evans", "Edwards", "Collins", "Reyes", "Stewart", "Morris", "Morales",
]

MAJORS = [
    "Computer Science", "Engineering", "Business Administration", "Biology",
    "Chemistry", "Physics", "Mathematics", "Economics", "Psychology",
    "Literature", "History", "Political Science", "Nursing", "Medicine",
    "Law", "Environmental Science", "Data Science", "Information Technology",
    "Mechanical Engineering", "Civil Engineering", "Electrical Engineering",
    "Finance", "Accounting", "Marketing", "Management", "Art", "Music",
]

NATIONALITIES = [
    "American", "British", "Canadian", "Australian", "Indian", "Chinese",
    "Japanese", "German", "French", "Spanish", "Mexican", "Brazilian",
    "Nigerian", "South African", "Italian", "Russian", "Korean", "Thai",
]

US_STATES = [
    "CA", "TX", "FL", "NY", "PA", "IL", "OH", "GA", "NC", "MI",
    "NJ", "VA", "WA", "AZ", "MA", "TN", "IN", "MD", "MO", "WI",
    "CO", "MN", "SC", "AL", "LA", "KY", "OR", "OK", "CT", "UT",
]


class DatabaseSetup:
    """Database setup and initialization"""
    
    def __init__(self):
        self.engine = create_engine(DATABASE_URL)
        self.Session = sessionmaker(bind=self.engine)
    
    def create_database(self):
        """Create all tables"""
        try:
            Base.metadata.create_all(self.engine)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Error creating database tables: {e}")
            raise
    
    def generate_student_data(self, count: int = 1000) -> list:
        """Generate random student data"""
        students = []
        base_date = datetime.now() - timedelta(days=1825)  # 5 years ago
        
        for i in range(count):
            enrollment_date = base_date + timedelta(days=random.randint(0, 1825))
            graduation_date = enrollment_date + timedelta(days=random.randint(730, 1460))  # 2-4 years
            
            student = StudentInfo(
                student_id=f"STU{str(i+1).zfill(6)}",
                first_name=random.choice(FIRST_NAMES),
                last_name=random.choice(LAST_NAMES),
                email=f"student{i+1}@university.edu",
                major=random.choice(MAJORS),
                gpa=round(random.uniform(2.0, 4.0), 2),
                enrollment_date=enrollment_date.date(),
                graduation_date=graduation_date.date(),
                phone=f"+1{random.randint(2000000000, 9999999999)}",
                address=f"{random.randint(100, 9999)} {random.choice(['Main', 'Oak', 'Maple', 'Pine', 'Elm', 'Cedar'])} St",
                city=random.choice(["Boston", "New York", "Chicago", "Los Angeles", "San Francisco", "Seattle", "Denver", "Austin", "Portland"]),
                state=random.choice(US_STATES),
                zip_code=f"{random.randint(10000, 99999)}",
                date_of_birth=(datetime.now() - timedelta(days=random.randint(6570, 8030))).date(),  # 18-22 years old
                nationality=random.choice(NATIONALITIES),
            )
            students.append(student)
        
        return students
    
    def populate_database(self, count: int = 1000):
        """Populate database with random student data"""
        try:
            session = self.Session()
            
            # Check if data already exists
            existing_count = session.query(StudentInfo).count()
            if existing_count > 0:
                logger.warning(f"Database already has {existing_count} records. Skipping population.")
                session.close()
                return
            
            logger.info(f"Generating {count} student records...")
            students = self.generate_student_data(count)
            
            # Batch insert
            session.add_all(students)
            session.commit()
            
            logger.info(f"Successfully populated database with {count} student records")
            session.close()
            
        except Exception as e:
            logger.error(f"Error populating database: {e}")
            if 'session' in locals():
                session.rollback()
                session.close()
            raise
    
    def get_all_students(self) -> list:
        """Retrieve all student records"""
        try:
            session = self.Session()
            students = session.query(StudentInfo).all()
            session.close()
            return students
        except Exception as e:
            logger.error(f"Error retrieving students: {e}")
            raise
    
    def get_student_count(self) -> int:
        """Get total student count"""
        try:
            session = self.Session()
            count = session.query(StudentInfo).count()
            session.close()
            return count
        except Exception as e:
            logger.error(f"Error getting student count: {e}")
            raise


def init_database():
    """Initialize database with tables and sample data"""
    setup = DatabaseSetup()
    setup.create_database()
    setup.populate_database(count=1000)
    return setup


if __name__ == "__main__":
    init_database()
    logger.info("Database initialization complete!")
