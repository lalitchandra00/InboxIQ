
from sqlalchemy.orm import Session
from sqlalchemy import select, func, or_
from sqlalchemy.dialects.postgresql import insert


from database.connection import engine
from database.models import Email


# CREATE: Save an email
def save_email(
    gmail_message_id,
    sender,
    subject,
    body,
    category,
    received_at=None,
    recipient=None,
    direction="received"
):
    with Session(engine) as session:

        statement = (
            insert(Email)
            .values(
                gmail_message_id=gmail_message_id,
                sender=sender,
                recipient=recipient,
                direction=direction,
                subject=subject,
                body=body,
                category=category,
                received_at=received_at
            )
            .on_conflict_do_nothing(
                index_elements=["gmail_message_id"]
            )
            .returning(Email.id)
        )

        result = session.execute(statement)
        email_id = result.scalar_one_or_none()

        session.commit()

        if email_id is None:
            print("Email already exists. Skipping duplicate.")
            return None

        print("Email saved successfully!")
        return email_id


# READ: Get an email using Gmail message ID
def get_email(gmail_message_id):

    with Session(engine) as session:

        statement = select(Email).where(
            Email.gmail_message_id == gmail_message_id
        )

        email = session.execute(statement).scalar_one_or_none()

        return email


# READ: Get one email using its database ID
def get_email_by_id(email_id):

    with Session(engine) as session:

        statement = select(Email).where(
            Email.id == email_id
        )

        return session.execute(statement).scalar_one_or_none()


# READ: Get all saved emails
def get_all_emails():

    with Session(engine) as session:

        statement = select(Email).order_by(Email.id.desc())

        emails = session.execute(statement).scalars().all()

        return emails


# UPDATE: Change an email category
def update_category(gmail_message_id, new_category):

    with Session(engine) as session:

        email = session.execute(
            select(Email).where(
                Email.gmail_message_id == gmail_message_id
            )
        ).scalar_one_or_none()

        if email is None:
            print("Email not found.")
            return False

        email.category = new_category

        session.commit()

        print("Email category updated successfully!")
        return True


# DELETE: Delete an email
def delete_email(gmail_message_id):

    with Session(engine) as session:

        email = session.execute(
            select(Email).where(
                Email.gmail_message_id == gmail_message_id
            )
        ).scalar_one_or_none()

        if email is None:
            print("Email not found.")
            return False

        session.delete(email)
        session.commit()

        print("Email deleted successfully!")
        return True

    # READ: Search, filter and paginate emails
def search_emails(search=None, category=None, skip=0, limit=10):

    with Session(engine) as session:

        statement = select(Email)
        count_statement = select(func.count()).select_from(Email)

        conditions = []

        if search:
            search_term = f"%{search.strip()}%"

            conditions.append(
                or_(
                    Email.sender.ilike(search_term),
                    Email.subject.ilike(search_term),
                    Email.body.ilike(search_term)
                )
            )

        if category:
            conditions.append(
                Email.category.ilike(category.strip())
            )

        if conditions:
            statement = statement.where(*conditions)
            count_statement = count_statement.where(*conditions)

        total = session.execute(count_statement).scalar_one()

        statement = (
            statement
            .order_by(Email.id.desc())
            .offset(skip)
            .limit(limit)
        )

        emails = session.execute(statement).scalars().all()

        return emails, total
