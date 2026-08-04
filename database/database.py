#(©)CodeXBotz



import datetime
import secrets
import pymongo, os
from config import DB_URI, DB_NAME, DAILY_LIMIT, VERIFY_PREMIUM_DAYS, VERIFY_TOKEN_TTL_MINUTES


dbclient = pymongo.MongoClient(DB_URI)
database = dbclient[DB_NAME]


user_data = database['users']
verify_tokens = database['verify_tokens']



async def present_user(user_id : int):
    found = user_data.find_one({'_id': user_id})
    return bool(found)

async def add_user(user_id: int, username):
    current_date = datetime.date.today()
    user_data.insert_one({
        '_id': user_id,
        'username' : username,
        'user_premium' : 'no',
        'premium_expiry' : None,
        'join_date' : current_date.strftime("%Y-%m-%d"),
        'new_user' : 'yes',
        'last_access' : current_date.strftime("%Y-%m-%d"),
        'daily_limit' : DAILY_LIMIT,
    })
    return

async def reset_daily_limit(user_id: int):
    try:
        current_date = datetime.date.today()
        daily_limit = DAILY_LIMIT
        result = user_data.update_one(
            {"_id": user_id},
            {"$set": {"last_access": current_date.strftime("%Y-%m-%d"), "daily_limit" : daily_limit}}
        )
        if result.matched_count == 1:
            return True  # Update successful
        else:
            return False  # User not found
    except Exception as e:
        return False  # Update failed

async def decrease_daily_limit(user_id: int):
    try:
        # First, find the user document by user_id
        user = user_data.find_one({"_id": user_id})

        if user:
            current_limit = user.get("daily_limit", 0)  # Get the current daily_limit, default to 0 if not found
            if current_limit > 0:
                new_limit = current_limit - 1  # Decrease the daily_limit by 1
                # Update the user's daily_limit in the database
                user_data.update_one({"_id": user_id}, {"$set": {"daily_limit": new_limit}})
                return True  # Decrease successful
            else:
                return False  # The user has already reached the limit
        else:
            return False  # User not found
    except Exception as e:
        return False  # Decrease failed


async def update_new_user(user_id: int):
    try:
        result = user_data.update_one(
            {"_id": user_id},
            {"$set": {"new_user": "no"}}
        )
        if result.matched_count == 1:
            return True  # Update successful
        else:
            return False  # User not found
    except Exception as e:
        return False  # Update failed


async def find_user(user_id : int):
    result = user_data.find_one({"_id": user_id})
    if result:
        # Include the specific fields you want to retrieve
        result = {
            '_id': result['_id'],
            'username': result['username'],
            'user_premium': result['user_premium'],
            # tidak semua user lama punya field ini, default None = permanen
            'premium_expiry': result.get('premium_expiry'),
            'join_date': result['join_date'],
            'last_access': result['last_access'],
            'new_user': result['new_user'],
            'daily_limit': result['daily_limit']
        }
    else:
        result = {"status": "Not Found"}
    return result

async def expire_premium(user_id: int):
    try:
        result = user_data.update_one(
            {"_id": user_id},
            {"$set": {"user_premium": "no", "premium_expiry": None}}
        )
        if result.matched_count == 1:
            return True  # Update successful
        else:
            return False  # User not found
    except Exception as e:
        return False  # Update failed

async def create_verify_token(user_id: int):
    token = secrets.token_urlsafe(24)
    now = datetime.datetime.utcnow()
    verify_tokens.insert_one({
        '_id': token,
        'user_id': user_id,
        'created_at': now,
        'expires_at': now + datetime.timedelta(minutes=VERIFY_TOKEN_TTL_MINUTES),
        'used': False,
    })
    return token

async def consume_verify_token(token: str, user_id: int):
    doc = verify_tokens.find_one({'_id': token})
    if not doc or doc['used'] or doc['user_id'] != user_id:
        return False  # token tidak ada, sudah dipakai, atau bukan punya user ini
    if datetime.datetime.utcnow() > doc['expires_at']:
        return False  # sudah kadaluarsa
    verify_tokens.update_one({'_id': token}, {'$set': {'used': True}})
    return True

async def grant_premium(user_id: int):
    expiry = (datetime.date.today() + datetime.timedelta(days=VERIFY_PREMIUM_DAYS)).strftime("%Y-%m-%d")
    try:
        result = user_data.update_one(
            {"_id": user_id},
            {"$set": {"user_premium": "yes", "premium_expiry": expiry}}
        )
        if result.matched_count == 1:
            return True  # Update successful
        else:
            return False  # User not found
    except Exception as e:
        return False  # Update failed

async def full_userbase():
    user_docs = user_data.find()
    user_ids = []
    for doc in user_docs:
        user_ids.append(doc['_id'])
        
    return user_ids

async def del_user(user_id: int):
    user_data.delete_one({'_id': user_id})
    return
