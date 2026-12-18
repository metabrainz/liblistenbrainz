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

import unittest

from liblistenbrainz import Listen
from liblistenbrainz.utils import _convert_api_payload_to_listen


class ListenReleaseGroupTestCase(unittest.TestCase):
    def test_missing_release_group_mbid_is_none_and_not_submitted(self):
        listen = Listen("Track", "Artist")

        self.assertIsNone(listen.release_group_mbid)
        info = listen._to_submit_payload()["track_metadata"].get("additional_info", {})
        self.assertNotIn("release_group_mbid", info)

    def test_release_group_mbid_is_submitted_as_a_string(self):
        mbid = "6b9b0d4e-3f4a-4b0e-9c1a-2d3e4f5a6b7c"
        listen = Listen("Track", "Artist", release_group_mbid=mbid)

        self.assertEqual(listen.release_group_mbid, mbid)
        info = listen._to_submit_payload()["track_metadata"]["additional_info"]
        self.assertEqual(info["release_group_mbid"], mbid)
        self.assertIsInstance(info["release_group_mbid"], str)

    def test_api_payload_keeps_a_release_group_mbid_string(self):
        mbid = "6b9b0d4e-3f4a-4b0e-9c1a-2d3e4f5a6b7c"
        listen = _convert_api_payload_to_listen({
            "listened_at": 1,
            "track_metadata": {
                "track_name": "Track",
                "artist_name": "Artist",
                "additional_info": {"release_group_mbid": mbid},
            },
        })

        self.assertEqual(listen.release_group_mbid, mbid)
