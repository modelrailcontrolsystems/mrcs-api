"""
Created on 3 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

Base class for tests that call the API app over an in-process HTTP client.

httpx.ASGITransport does not run the app lifespan, so the test must run it itself. Each IsolatedAsyncioTestCase
test has its own event loop, so the lifespan is entered and exited for each test.

Teardown is registered as cleanups, so it runs even if a subclass's asyncSetUp(..) fails after super().asyncSetUp().
Cleanups run in reverse order: close the client, exit the lifespan, then kill all DB clients.

https://fastapi.tiangolo.com/advanced/async-tests/
"""

import httpx
from fastapi import FastAPI

from mrcs_api.app.main import app
from mrcs_control.db.db_client import DbClient
from mrcs_control.test.db_test_case import DbAsyncTestCase


# --------------------------------------------------------------------------------------------------------------------

class APITestCase(DbAsyncTestCase):
    """
    Base class for API tests - self.client is an httpx.AsyncClient bound to the app, with the lifespan running.
    Subclasses that override asyncSetUp(..) must call super() first.
    """

    app: FastAPI = app

    client: httpx.AsyncClient


    async def asyncSetUp(self):
        await super().asyncSetUp()

        self.addCleanup(DbClient.kill_all)

        lifespan = self.app.router.lifespan_context(self.app)
        await lifespan.__aenter__()
        self.addAsyncCleanup(lifespan.__aexit__, None, None, None)

        transport = httpx.ASGITransport(app=self.app)
        self.client = httpx.AsyncClient(transport=transport, base_url='http://test', follow_redirects=True)
        self.addAsyncCleanup(self.client.aclose)
