"""
Created on 14 Dec 2025

@author: Bruno Beloff (bbeloff@me.com)

https://fastapi.tiangolo.com/tutorial/testing/#extended-fastapi-app-file
"""

import unittest
from datetime import timedelta

from mrcs_api.models.user import APIUser
from mrcs_api.security.token import APIJWT
from mrcs_control.test.db_test_case import DbTestCase
from mrcs_core.security.token import TokenData


# --------------------------------------------------------------------------------------------------------------------

class TestToken(DbTestCase):

    def test_construct(self):
        user = self.load_jsonable(APIUser, 'saved_user.json')
        delta = timedelta(hours=12)
        jwt = APIJWT.construct(user, delta)

        assert jwt.access.data.sub == user.uid
        assert jwt.access.data.scopes == {'OBSERVE', 'MANAGE_USER_ACCOUNTS', 'OPERATE_EQUIPMENT', 'ALTER_LAYOUT'}
        assert jwt.access.expires_delta == delta


    def test_fail(self):
        user = self.load_jsonable(APIUser, 'new_user.json')
        delta = timedelta(hours=12)

        try:
            APIJWT.construct(user, delta)
        except ValueError as exc:
            assert str(exc) == 'the user must have a valid uid'


    def test_encoded(self):
        user = self.load_jsonable(APIUser, 'saved_user.json')
        delta = timedelta(hours=12)
        jwt = APIJWT.construct(user, delta)
        encoded = jwt.encode()

        assert len(encoded.access_token) > 100
        assert encoded.token_type == 'bearer'


    def test_decoded(self):
        user = self.load_jsonable(APIUser, 'saved_user.json')
        delta = timedelta(hours=12)
        jwt = APIJWT.construct(user, delta)
        encoded = jwt.encode()
        decoded = TokenData.decode(encoded.access_token)

        assert decoded.sub == user.uid
        assert decoded.scopes == {'OBSERVE', 'ALTER_LAYOUT', 'OPERATE_EQUIPMENT', 'MANAGE_USER_ACCOUNTS'}


if __name__ == "__main__":
    unittest.main()
