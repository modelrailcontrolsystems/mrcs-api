"""
Created on 6 Dec 2025

@author: Bruno Beloff (bbeloff@me.com)

https://fastapi.tiangolo.com/tutorial/testing/#extended-fastapi-app-file
https://fastapi.tiangolo.com/tutorial/testing/#using-testclient
"""

import json

from mrcs_api.test.api_test_case import APITestCase
from mrcs_core.data.iso_datetime import ISODatetime
from mrcs_core.operations.time.clock import Clock
from mrcs_core.security.token import JWT
from mrcs_core.sys.host import Host


# --------------------------------------------------------------------------------------------------------------------

class TestTime(APITestCase):

    @classmethod
    def tearDownClass(cls):
        Clock.delete(Host)
        super().tearDownClass()


    async def asyncSetUp(self):
        await super().asyncSetUp()

        self.token = await self.__authorise()


    async def test_now(self):
        response = await self.client.get('/time/now/')
        assert response.status_code == 200
        now = ISODatetime.construct_from_jdict(response.json())
        assert now is not None


    async def test_conf(self):
        response = await self.client.get('/time/conf/')
        assert response.status_code == 200
        conf = Clock.construct_from_jdict(response.json())
        assert conf is not None


    async def test_set(self):
        headers = self.token.as_header()
        conf = {'is_running': True, 'speed': 4, 'year': 2025, 'month': 1, 'day': 2, 'hour': 6}
        response = await self.client.put('/time/set/', headers=headers, json=conf)
        assert response.status_code == 200
        now = ISODatetime.construct_from_jdict(response.json())
        assert now is not None


    async def test_run(self):
        clock = Clock.set(False, 4, 2025, 1, 2, 6)
        clock.save(Host)

        headers = self.token.as_header()
        response = await self.client.patch('/time/run/', headers=headers)
        assert response.status_code == 200
        now = ISODatetime.construct_from_jdict(response.json())
        assert now is not None


    async def test_delete(self):
        headers = self.token.as_header()
        response = await self.client.delete('/time/delete/', headers=headers)
        assert response.status_code == 200
        now = ISODatetime.construct_from_jdict(response.json())
        assert now is not None


    # ----------------------------------------------------------------------------------------------------------------

    async def __authorise(self) -> JWT:
        form = {'grant_type': 'password', 'username': 'bbeloff1@me.com', 'password': 'pass'}
        response = await self.client.post('/session', data=form)

        return JWT.construct_from_jdict(json.loads(response.content))
