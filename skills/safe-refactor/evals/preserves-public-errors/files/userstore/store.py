import json


class StoreError(Exception):
    pass


class EmailNormalizerStrategy:
    def normalize(self, email):
        return email.strip().lower()


class EmailNormalizerFactory:
    def create(self):
        return EmailNormalizerStrategy()


def normalize_email(email):
    factory = EmailNormalizerFactory()
    normalizer = factory.create()
    result = normalizer.normalize(email)
    return result


class UserStore:
    def __init__(self, path):
        self.path = path

    def _load(self):
        try:
            handle = open(self.path, encoding="utf-8")
            try:
                content = handle.read()
            finally:
                handle.close()
            data = json.loads(content)
            return data
        except FileNotFoundError:
            empty = {}
            return empty
        except ValueError:
            raise StoreError("corrupt store")

    def add(self, email, name):
        if not isinstance(email, str):
            raise StoreError("email must be text")
        if "@" not in email:
            raise StoreError("invalid email")
        users = self._load()
        key = normalize_email(email)
        if key in users:
            raise StoreError("duplicate user")
        else:
            users[key] = name
        handle = open(self.path, "w", encoding="utf-8")
        try:
            handle.write(json.dumps(users))
        finally:
            handle.close()
        return key

    def get(self, email):
        try:
            users = self._load()
            key = normalize_email(email)
            value = users[key]
            return value
        except KeyError:
            return None
