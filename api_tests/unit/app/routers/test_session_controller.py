"""
Created on 15 Dec 2025

@author: Bruno Beloff (bbeloff@me.com)

https://fastapi.tiangolo.com/tutorial/testing/#extended-fastapi-app-file
https://fastapi.tiangolo.com/tutorial/testing/#using-testclient
"""

import json

from mrcs_api.test.api_test_case import APITestCase
from mrcs_control.admin.user.persistent_user import PersistentUser
from mrcs_control.db.db_client import DbClient
from mrcs_core.security.token import JWT


# --------------------------------------------------------------------------------------------------------------------

class TestSessionController(APITestCase):

    async def asyncSetUp(self):
        await super().asyncSetUp()
        self.__setup_db()


    async def test_log_on(self):
        form = {'grant_type': 'password', 'username': 'bbeloff1@me.com', 'password': 'pass'}
        response = await self.client.post('/session', data=form)
        assert response.status_code == 201
        token = JWT.construct_from_jdict(json.loads(response.content.decode()))
        assert len(token.access.data) > 100


    # ----------------------------------------------------------------------------------------------------------------

    @classmethod
    def __setup_db(cls):
        PersistentUser.recreate_tables()

        obj1 = cls.load_jsonable(PersistentUser, 'new_user1.json')
        obj1 = obj1.save(password='pass')

        obj2 = cls.load_jsonable(PersistentUser, 'new_user2.json')
        obj2 = obj2.save(password='pass')

        DbClient.kill_all()

        return obj1, obj2
