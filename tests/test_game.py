import unittest
from game import Game

class TestGame(unittest.TestCase):
    def home(self, mode):
        g=Game(mode)
        g.tick(2.99)
        self.assertIsNone(g.action())
        g.tick(3)
        self.assertEqual(g.action(),"battle_start")
        return g

    def play(self, g, screens):
        g.act("battle_start",4)
        g.tick(7.99)
        self.assertIsNone(g.action())
        g.tick(8)
        for screen in screens+["result"]:
            self.assertEqual(g.action(),screen)
            g.act(screen,9)
        self.assertEqual(g.state,"home")

    def test_basic(self):
        g=self.home(1)
        for _ in range(5):
            self.play(g,[])
        self.assertEqual(g.count,5)

    def test_loop(self):
        for m in (2,3):
            g=self.home(m)
            for screens in [[],["levelup"],["event"],["levelup","event"],[]]:
                self.play(g,screens)
            self.assertEqual((g.count,g.xp,g.gems),(5,2,2))

    def test_select_reset(self):
        g=self.home(2)
        g.act("skip",3)
        self.play(g,["levelup"])
        g.act("1",10)
        self.assertEqual((g.state,g.count,g.xp,g.next_index()),("load",0,0,0))

    def test_exit(self):
        g=self.home(3)
        g.act("battle_start",4)
        g.act("exit",5)
        g.act("exit",6)
        g.tick(12)
        self.assertEqual(g.state,"close")
        g.act("cancel",13)
        g.tick(15)
        self.assertEqual(g.state,"fight")
        g.tick(16)
        self.assertEqual(g.state,"result")
        g.act("exit",17)
        g.act("close",18)
        self.assertEqual(g.state,"done")

if __name__ == "__main__":
    unittest.main()

# SPDX-License-Identifier: MIT
# Copyright (c) 2026 SkyLoop contributors
# See LICENSE for the MIT License text.
