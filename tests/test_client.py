# liblistenbrainz - A simple client library for ListenBrainz
# Copyright (C) 2020 Param Singh <iliekcomputers@gmail.com>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

import json
import os
import liblistenbrainz
import requests_mock
import time
import unittest
import uuid

from liblistenbrainz import errors
from liblistenbrainz.utils import _convert_api_payload_to_listen
from unittest import mock

TEST_DATA_DIR = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'testdata')


class ListenBrainzClientTestCase(unittest.TestCase):

    def setUp(self):
        self.client = liblistenbrainz.ListenBrainz()

    @requests_mock.Mocker()
    def test_get_injects_auth_token_if_available(self, m):
        m.get('https://api.listenbrainz.org/1/validate-token', json={'valid': True})
        m.get('https://api.listenbrainz.org/1/user/iliekcomputers/listens', json={'payload': {}})

        self.client._get('/1/user/iliekcomputers/listens')
        self.assertEqual(m.call_count, 1)
        self.assertNotIn('Authorization', m.last_request.headers)

        auth_token = str(uuid.uuid4())
        self.client.set_auth_token(auth_token)
        self.client._get('/1/user/iliekcomputers/listens')
        self.assertEqual(m.call_count, 3)
        self.assertIn('Authorization', m.last_request.headers)
        self.assertEqual(m.last_request.headers['Authorization'], f'Token {auth_token}')

    @requests_mock.Mocker()
    def test_post_injects_auth_token_if_available(self, m):
        m.get('https://api.listenbrainz.org/1/validate-token', json={'valid': True})
        m.post('https://api.listenbrainz.org/1/user/iliekcomputers/listens', json={'payload': {}})
        self.client._post('/1/user/iliekcomputers/listens')
        self.assertEqual(m.call_count, 1)
        self.assertNotIn('Authorization', m.last_request.headers)

        auth_token = str(uuid.uuid4())
        self.client.set_auth_token(auth_token)
        self.client._post('/1/user/iliekcomputers/listens')
        self.assertEqual(m.call_count, 3)
        self.assertIn('Authorization', m.last_request.headers)
        self.assertEqual(m.last_request.headers['Authorization'], f'Token {auth_token}')

    def test_client_get_listens(self):
        self.client._get = mock.MagicMock()
        with open(os.path.join(TEST_DATA_DIR, 'get_listens_happy_path_response.json')) as f:
            response_json = json.load(f)
        self.client._get.return_value = response_json
        received_listens = self.client.get_listens('iliekcomputers')
        expected_listens = response_json['payload']['listens']
        self.client._get.assert_called_once_with(
            '/1/user/iliekcomputers/listens',
            params={},
        )
        for i in range(len(expected_listens)):
            self.assertEqual(received_listens[i].listened_at, expected_listens[i]['listened_at'])
            self.assertEqual(received_listens[i].track_name, expected_listens[i]['track_metadata']['track_name'])


    def test_client_get_listens_with_max_ts(self):
        ts = int(time.time())
        self.client._get = mock.MagicMock()
        with open(os.path.join(TEST_DATA_DIR, 'get_listens_happy_path_response.json')) as f:
            response_json = json.load(f)
        self.client._get.return_value = response_json
        received_listens = self.client.get_listens('iliekcomputers', max_ts=ts)
        self.client._get.assert_called_once_with(
            '/1/user/iliekcomputers/listens',
            params={'max_ts': ts},
        )
        expected_listens = response_json['payload']['listens']
        for i in range(len(expected_listens)):
            self.assertEqual(received_listens[i].listened_at, expected_listens[i]['listened_at'])
            self.assertEqual(received_listens[i].track_name, expected_listens[i]['track_metadata']['track_name'])

    def test_client_get_listens_with_min_ts(self):
        ts = int(time.time())
        self.client._get = mock.MagicMock()
        with open(os.path.join(TEST_DATA_DIR, 'get_listens_happy_path_response.json')) as f:
            response_json = json.load(f)
        self.client._get.return_value = response_json
        received_listens = self.client.get_listens('iliekcomputers', min_ts=ts)
        self.client._get.assert_called_once_with(
            '/1/user/iliekcomputers/listens',
            params={'min_ts': ts},
        )
        expected_listens = response_json['payload']['listens']
        for i in range(len(expected_listens)):
            self.assertEqual(received_listens[i].listened_at, expected_listens[i]['listened_at'])
            self.assertEqual(received_listens[i].track_name, expected_listens[i]['track_metadata']['track_name'])

    def test_client_get_listens_with_count(self):
        self.client._get = mock.MagicMock()
        with open(os.path.join(TEST_DATA_DIR, 'get_listens_happy_path_response.json')) as f:
            response_json = json.load(f)
        self.client._get.return_value = response_json
        received_listens = self.client.get_listens('iliekcomputers', count=50)
        self.client._get.assert_called_once_with(
            '/1/user/iliekcomputers/listens',
            params={'count': 50},
        )
        expected_listens = response_json['payload']['listens']
        for i in range(len(expected_listens)):
            self.assertEqual(received_listens[i].listened_at, expected_listens[i]['listened_at'])
            self.assertEqual(received_listens[i].track_name, expected_listens[i]['track_metadata']['track_name'])

    def test_client_get_playing_now(self):
        self.client._get = mock.MagicMock()
        with open(os.path.join(TEST_DATA_DIR, 'get_playing_now_happy_path_response.json')) as f:
            response_json = json.load(f)
        self.client._get.return_value = response_json
        received_listen = self.client.get_playing_now('iliekcomputers')
        self.client._get.assert_called_once_with(
            '/1/user/iliekcomputers/playing-now',
        )
        expected_listen = response_json['payload']['listens'][0]
        self.assertIsNotNone(received_listen)
        self.assertIsNone(received_listen.listened_at)
        self.assertEqual(received_listen.track_name, expected_listen['track_metadata']['track_name'])

    def test_client_get_playing_now_no_listen(self):
        self.client._get = mock.MagicMock()
        with open(os.path.join(TEST_DATA_DIR, 'no_playing_now.json')) as f:
            response_json = json.load(f)
        self.client._get.return_value = response_json
        received_listen = self.client.get_playing_now('iliekcomputers')
        self.client._get.assert_called_once_with(
            '/1/user/iliekcomputers/playing-now',
        )
        self.assertIsNone(received_listen)

    def test_client_get_listens_exposes_mbid_mapping(self):
        self.client._get = mock.MagicMock()
        with open(os.path.join(TEST_DATA_DIR, 'get_listens_with_mbid_mapping_response.json')) as f:
            response_json = json.load(f)
        self.client._get.return_value = response_json
        received_listens = self.client.get_listens('naptime_oclock')
        expected_listens = response_json['payload']['listens']

        # a listen that ListenBrainz has mapped to MusicBrainz exposes the whole mapping
        mapping = received_listens[0].mbid_mapping
        self.assertEqual(mapping, expected_listens[0]['track_metadata']['mbid_mapping'])
        self.assertEqual(mapping['recording_mbid'], '6511bc70-661a-48fb-a751-c23a0ee86331')
        self.assertEqual(mapping['artists'][0]['artist_credit_name'], 'Run the Jewels')

        # a listen without a mapping gets an empty dict, like additional_info
        self.assertEqual(received_listens[1].mbid_mapping, {})

    def test_listen_mbid_mapping_defaults(self):
        self.assertEqual(liblistenbrainz.Listen(track_name='Fade', artist_name='Kanye West').mbid_mapping, {})

        # the API may send the key with a null value for listens it could not map
        listen = _convert_api_payload_to_listen({
            'listened_at': 1587245842,
            'track_metadata': {
                'track_name': 'Harbour',
                'artist_name': 'SOHN',
                'mbid_mapping': None,
            },
        })
        self.assertEqual(listen.mbid_mapping, {})

    def test_mbid_mapping_not_in_submit_payload(self):
        # mbid_mapping is computed by ListenBrainz, so it must never be sent back on submit
        listen = liblistenbrainz.Listen(
            track_name='Fade',
            artist_name='Kanye West',
            listened_at=1587245842,
            mbid_mapping={'recording_mbid': '6511bc70-661a-48fb-a751-c23a0ee86331'},
        )
        payload = listen._to_submit_payload()
        self.assertNotIn('mbid_mapping', payload)
        self.assertNotIn('mbid_mapping', payload['track_metadata'])
        self.assertNotIn('additional_info', payload['track_metadata'])

    @requests_mock.Mocker()
    def test_submit_single_listen(self, m):
        m.get('https://api.listenbrainz.org/1/validate-token', json={'valid': True})
        m.post('https://api.listenbrainz.org/1/submit-listens', json={'status': 'ok'})
        ts = int(time.time())
        listen = liblistenbrainz.Listen(
            track_name="Fade",
            artist_name="Kanye West",
            release_name="The Life of Pablo",
            listened_at=ts,
        )

        expected_payload = {
            'listen_type': 'single',
            'payload': [
                {
                    'listened_at': ts,
                    'track_metadata': {
                        'track_name': 'Fade',
                        'artist_name': 'Kanye West',
                        'release_name': 'The Life of Pablo',
                    }
                }
            ]
        }

        auth_token = str(uuid.uuid4())
        self.client.set_auth_token(auth_token)
        response = self.client.submit_single_listen(listen)
        self.assertEqual(m.last_request.json(), expected_payload)
        self.assertIn('Authorization', m.last_request.headers)
        self.assertEqual(m.last_request.headers['Authorization'], f'Token {auth_token}')
        self.assertEqual(response['status'], 'ok')

    @requests_mock.Mocker()
    def test_submit_payload_exceptions(self, m):
        m.get('https://api.listenbrainz.org/1/validate-token', json={'valid': True})
        ts = int(time.time())
        listen = liblistenbrainz.Listen(
            track_name="Fade",
            artist_name="Kanye West",
            release_name="The Life of Pablo",
            listened_at=ts,
        )

        # check that it doesn't try to submit without an auth token
        with self.assertRaises(errors.AuthTokenRequiredException):
            self.client.submit_multiple_listens([listen])

        # now, we set an auth token
        auth_token = str(uuid.uuid4())
        self.client.set_auth_token(auth_token)

        # check that we don't allow submission of zero listens
        with self.assertRaises(errors.EmptyPayloadException):
            self.client.submit_multiple_listens([])

        # test that we check for validity of listen types
        with self.assertRaises(errors.UnknownListenTypeException):
            self.client._post_submit_listens([listen], 'unknown listen type')

        # test that we don't allow submission of multiple listens
        # with the "single" or "playing now" types
        with self.assertRaises(errors.TooManyListensException):
            self.client._post_submit_listens([listen, listen], 'single')

        with self.assertRaises(errors.TooManyListensException):
            self.client._post_submit_listens([listen, listen], 'playing_now')

        # test that we don't submit timestamps for playingnow listens
        with self.assertRaises(errors.ListenedAtInPlayingNowException):
            self.client.submit_playing_now(listen)

    @requests_mock.Mocker()
    def test_set_auth_token_invalid_token(self, m):
        m.get('https://api.listenbrainz.org/1/validate-token', json={'valid': False})

        with self.assertRaises(errors.InvalidAuthTokenException):
            self.client.set_auth_token(str(uuid.uuid4()))

    @requests_mock.Mocker()
    def test_custom_api_base_url(self, m):
        self.client.api_base_url = 'http://example.com/apis/listenbrainz'
        expected_url = 'http://example.com/apis/listenbrainz/1/validate-token'
        m.get(expected_url, json={'valid': True})

        auth_token = str(uuid.uuid4())
        self.client.set_auth_token(auth_token)

        self.assertEqual(m.call_count, 1)
        self.assertEqual(m.last_request.url, expected_url)
        self.assertEqual(self.client._auth_token, auth_token)

    @requests_mock.Mocker()
    def test_set_auth_token_valid_token(self, m):
        m.get('https://api.listenbrainz.org/1/validate-token', json={'valid': True})
        auth_token = str(uuid.uuid4())
        self.client.set_auth_token(auth_token)
        self.assertEqual(auth_token, self.client._auth_token)

    @requests_mock.Mocker()
    def test_post_api_exceptions(self, m):
        m.get('https://api.listenbrainz.org/1/validate-token', json={'valid': True})
        m.post('https://api.listenbrainz.org/1/submit-listens', status_code=401,
               json={'code': 401, 'error': 'Unauthorized'})

        # set auth token
        auth_token = str(uuid.uuid4())
        self.client.set_auth_token(auth_token)

        # create a listen
        ts = int(time.time())
        listen = liblistenbrainz.Listen(
            track_name="Fade",
            artist_name="Kanye West",
            release_name="The Life of Pablo",
            listened_at=ts,
        )

        # assert that submitting it raises a ListenBrainzAPIException
        with self.assertRaises(errors.ListenBrainzAPIException):
            self.client.submit_single_listen(listen)

    @requests_mock.Mocker()
    def test_get_api_exceptions(self, m):
        m.get('https://api.listenbrainz.org/1/user/iliekcomputers/listens', status_code=401,
              json={'code': 401, 'error': 'Unauthorized'})

        # assert that getting listens raises a ListenBrainzAPIException
        with self.assertRaises(errors.ListenBrainzAPIException):
            self.client.get_listens('iliekcomputers')

    @mock.patch('liblistenbrainz.client.requests.Session.get')
    def test_get_user_recommendation_recordings(self, mock_requests_get):
        mock_requests_get.return_value = mock.MagicMock()
        with self.assertRaises(ValueError):
            self.client.get_user_recommendation_recordings("boo", "bad artist type")

        mock_requests_get.reset_mock()
        mock_requests_get.return_value = mock.MagicMock()
        self.client.get_user_recommendation_recordings("iliekcomputers", "top", offset=3, count=2)
        mock_requests_get.assert_called_once_with(
            'https://api.listenbrainz.org/1/cf/recommendation/user/iliekcomputers/recording',
            params={
                'artist_type': 'top',
                'count': 2,
                'offset': 3
            },
            headers={},
        )

        mock_requests_get.reset_mock()
        mock_requests_get.return_value = mock.MagicMock()
        self.client.get_user_recommendation_recordings("iliekcomputers", "similar", offset=3, count=2)
        mock_requests_get.assert_called_once_with(
            'https://api.listenbrainz.org/1/cf/recommendation/user/iliekcomputers/recording',
            params={
                'artist_type': 'similar',
                'count': 2,
                'offset': 3
            },
            headers={},
        )

    def test_get_user_listen_count(self):
        self.client._get = mock.MagicMock()

        test_response = {"payload": {"count": 111487}}
        self.client._get.return_value = test_response
        returned_count = self.client.get_user_listen_count('iliekcomputers')
        self.client._get.assert_called_once_with('/1/user/iliekcomputers/listen-count')

        self.assertEqual(returned_count, test_response['payload']['count'])