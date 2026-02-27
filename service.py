from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


async def get_users(request: Request, db: Session):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    # db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        # db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_expenses(request: Request, db: Session):

    query = db.query(models.Expenses)

    expenses_all = query.all()
    expenses_all = (
        [new_data.to_dict() for new_data in expenses_all]
        if expenses_all
        else expenses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_all": expenses_all},
    }
    return res


async def get_expenses_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Expenses)
    query = query.filter(and_(models.Expenses.id == id))

    expenses_one = query.first()

    expenses_one = (
        (
            expenses_one.to_dict()
            if hasattr(expenses_one, "to_dict")
            else vars(expenses_one)
        )
        if expenses_one
        else expenses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_one": expenses_one},
    }
    return res


async def post_expenses(
    request: Request,
    db: Session,
    raw_data: schemas.PostExpenses,
):
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    amount: float = raw_data.amount
    merchant_name: str = raw_data.merchant_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount": amount,
        "user_id": user_id,
        "category_id": category_id,
        "created_at_dt": created_at_dt,
        "merchant_name": merchant_name,
    }
    new_expenses = models.Expenses(**record_to_be_added)
    db.add(new_expenses)
    db.commit()
    # db.refresh(new_expenses)
    expenses_inserted_record = new_expenses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_inserted_record": expenses_inserted_record},
    }
    return res


async def put_expenses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExpensesId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    amount: float = raw_data.amount
    merchant_name: str = raw_data.merchant_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Expenses)
    query = query.filter(and_(models.Expenses.id == id))
    expenses_edited_record = query.first()

    if expenses_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "user_id": user_id,
            "category_id": category_id,
            "created_at_dt": created_at_dt,
            "merchant_name": merchant_name,
        }.items():
            setattr(expenses_edited_record, key, value)

        db.commit()

        # db.refresh(expenses_edited_record)

        expenses_edited_record = (
            expenses_edited_record.to_dict()
            if hasattr(expenses_edited_record, "to_dict")
            else vars(expenses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_edited_record": expenses_edited_record},
    }
    return res


async def delete_expenses_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Expenses)
    query = query.filter(and_(models.Expenses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        expenses_deleted = record_to_delete.to_dict()
    else:
        expenses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_deleted": expenses_deleted},
    }
    return res


async def get_user_settings(request: Request, db: Session):

    query = db.query(models.UserSettings)

    user_settings_all = query.all()
    user_settings_all = (
        [new_data.to_dict() for new_data in user_settings_all]
        if user_settings_all
        else user_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_all": user_settings_all},
    }
    return res


async def get_user_settings_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    user_settings_one = query.first()

    user_settings_one = (
        (
            user_settings_one.to_dict()
            if hasattr(user_settings_one, "to_dict")
            else vars(user_settings_one)
        )
        if user_settings_one
        else user_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_one": user_settings_one},
    }
    return res


async def post_user_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    currency_code: str = raw_data.currency_code
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "currency_code": currency_code,
    }
    new_user_settings = models.UserSettings(**record_to_be_added)
    db.add(new_user_settings)
    db.commit()
    # db.refresh(new_user_settings)
    user_settings_inserted_record = new_user_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_inserted_record": user_settings_inserted_record},
    }
    return res


async def put_user_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserSettingsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    currency_code: str = raw_data.currency_code
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))
    user_settings_edited_record = query.first()

    if user_settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "currency_code": currency_code,
        }.items():
            setattr(user_settings_edited_record, key, value)

        db.commit()

        # db.refresh(user_settings_edited_record)

        user_settings_edited_record = (
            user_settings_edited_record.to_dict()
            if hasattr(user_settings_edited_record, "to_dict")
            else vars(user_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_edited_record": user_settings_edited_record},
    }
    return res


async def delete_user_settings_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_settings_deleted = record_to_delete.to_dict()
    else:
        user_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_deleted": user_settings_deleted},
    }
    return res


async def get_receipts(request: Request, db: Session):

    query = db.query(models.Receipts)

    receipts_all = query.all()
    receipts_all = (
        [new_data.to_dict() for new_data in receipts_all]
        if receipts_all
        else receipts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"receipts_all": receipts_all},
    }
    return res


async def get_receipts_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Receipts)
    query = query.filter(and_(models.Receipts.id == id))

    receipts_one = query.first()

    receipts_one = (
        (
            receipts_one.to_dict()
            if hasattr(receipts_one, "to_dict")
            else vars(receipts_one)
        )
        if receipts_one
        else receipts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"receipts_one": receipts_one},
    }
    return res


async def post_receipts(
    request: Request,
    db: Session,
    raw_data: schemas.PostReceipts,
):
    expense_id: Union[int, float] = raw_data.expense_id
    image_url: str = raw_data.image_url
    is_processed: Union[int, float] = raw_data.is_processed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "image_url": image_url,
        "expense_id": expense_id,
        "is_processed": is_processed,
        "created_at_dt": created_at_dt,
    }
    new_receipts = models.Receipts(**record_to_be_added)
    db.add(new_receipts)
    db.commit()
    # db.refresh(new_receipts)
    receipts_inserted_record = new_receipts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"receipts_inserted_record": receipts_inserted_record},
    }
    return res


async def put_receipts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReceiptsId,
):
    id: Union[int, float] = raw_data.id
    expense_id: Union[int, float] = raw_data.expense_id
    image_url: str = raw_data.image_url
    is_processed: Union[int, float] = raw_data.is_processed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Receipts)
    query = query.filter(and_(models.Receipts.id == id))
    receipts_edited_record = query.first()

    if receipts_edited_record:
        for key, value in {
            "id": id,
            "image_url": image_url,
            "expense_id": expense_id,
            "is_processed": is_processed,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(receipts_edited_record, key, value)

        db.commit()

        # db.refresh(receipts_edited_record)

        receipts_edited_record = (
            receipts_edited_record.to_dict()
            if hasattr(receipts_edited_record, "to_dict")
            else vars(receipts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"receipts_edited_record": receipts_edited_record},
    }
    return res


async def delete_receipts_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Receipts)
    query = query.filter(and_(models.Receipts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        receipts_deleted = record_to_delete.to_dict()
    else:
        receipts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"receipts_deleted": receipts_deleted},
    }
    return res


async def get_categories(request: Request, db: Session):

    query = db.query(models.Categories)

    categories_all = query.all()
    categories_all = (
        [new_data.to_dict() for new_data in categories_all]
        if categories_all
        else categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_all": categories_all},
    }
    return res


async def get_categories_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    categories_one = query.first()

    categories_one = (
        (
            categories_one.to_dict()
            if hasattr(categories_one, "to_dict")
            else vars(categories_one)
        )
        if categories_one
        else categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_one": categories_one},
    }
    return res


async def post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategories,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    budget_limit: float = raw_data.budget_limit
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "budget_limit": budget_limit,
        "created_at_dt": created_at_dt,
    }
    new_categories = models.Categories(**record_to_be_added)
    db.add(new_categories)
    db.commit()
    # db.refresh(new_categories)
    categories_inserted_record = new_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_inserted_record": categories_inserted_record},
    }
    return res


async def put_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoriesId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    budget_limit: float = raw_data.budget_limit
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))
    categories_edited_record = query.first()

    if categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "budget_limit": budget_limit,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(categories_edited_record, key, value)

        db.commit()

        # db.refresh(categories_edited_record)

        categories_edited_record = (
            categories_edited_record.to_dict()
            if hasattr(categories_edited_record, "to_dict")
            else vars(categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_edited_record": categories_edited_record},
    }
    return res


async def delete_categories_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        categories_deleted = record_to_delete.to_dict()
    else:
        categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_deleted": categories_deleted},
    }
    return res
