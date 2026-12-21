"""Sky Loop | Windows 11 / Python 3.9+ / Tk 8.6"""
import sys
import time
import math
import tkinter as tk
from pathlib import Path

BASE = Path(__file__).resolve().parent
TITLE = "練習用ゲーム"
INK = "#16213a"
MINT = "#62e4ce"
WHITE = "#f2f7ff"
MUTED = "#adbed6"
CYCLE = [(), ("levelup",), ("event",), ("levelup", "event")]
NEXT = ["通常", "レベルアップ", "イベント", "両方"]
MESSAGES = {
    "load": "浮島への航路を確認中…",
    "home": "草原の番人が現れた！",
    "fight": "戦闘中…　自動で攻撃します",
    "levelup": "レベルアップ！　下のボタンで続行",
    "event": "宝箱を発見！　下のボタンで受け取る",
    "result": "勝利！　戦闘結果を押してホームへ",
    "close": "ゲームを終了しますか？",
}

class Game:
    def __init__(self, mode=2, now=0):
        self.reset(mode, now)

    def reset(self, mode, now):
        self.mode = mode
        self.count = self.xp = self.gems = 0
        self.state = "load"
        self.start = now
        self.queue = []
        self.pattern = 0
        self.previous = None

    def tick(self, now):
        if self.state == "load" and now-self.start >= 3:
            self.state = "home"
        if self.state == "fight" and now-self.start >= 4:
            self.state = self.queue.pop(0)

    def act(self, key, now):
        if key == "exit":
            if self.state != "close":
                self.previous = (self.state, now)
                self.state = "close"
            return
        if self.state == "close":
            if key == "cancel":
                self.state, since = self.previous
                self.start += now-since
            elif key == "close":
                self.state = "done"
            return
        if key in ("1","2","3"):
            self.reset(int(key), now)
        elif key == "skip" and self.state == "home" and self.mode != 1:
            self.pattern = (self.pattern+1)%4
        elif key == "battle_start" and self.state == "home":
            self.state = "fight"
            self.start = now
            self.queue = list(CYCLE[self.next_index()]) + ["result"]
            self.pattern = (self.next_index()+1)%4
        elif self.state == key and key in ("levelup","event"):
            if key == "levelup":
                self.xp += 1
            else:
                self.gems += 1
            self.state = self.queue.pop(0)
        elif key == "result" and self.state == "result":
            self.count += 1
            self.state = "home"

    def next_index(self):
        return 0 if self.mode == 1 else self.pattern%4

    def action(self):
        if self.state == "home":
            return "battle_start"
        if self.state in ("levelup","event","result","close"):
            return self.state
        return None

class App:
    def __init__(self, root, mode):
        self.root = root
        root.title(TITLE)
        root.resizable(False,False)
        self.canvas = tk.Canvas(root,width=800,height=528,bg=INK,highlightthickness=0,bd=0)
        self.canvas.pack()
        self.images = {f.stem:tk.PhotoImage(file=str(f))
                       for path in (BASE, BASE/"art") for f in path.glob("*.png")
                       if f.stem in ("home","battle_start","close","levelup","result","event","bot","sprout","sky")}
        root.iconphoto(True,self.images["bot"])
        self.game = Game(mode,time.monotonic())
        self.last = None
        root.protocol("WM_DELETE_WINDOW",lambda:self.act("exit"))
        root.bind("<Escape>",lambda e:self.act("cancel" if self.game.state=="close" else "exit"))
        for n in "123":
            root.bind("<F"+n+">",lambda e,key=n:self.act(key))
        root.bind("<F5>",lambda e:self.act(str(self.game.mode)))
        self.canvas.bind("<Button-1>",self.click)
        self.boxes = []
        self.frame()

    def act(self, key):
        self.game.act(key,time.monotonic())
        if self.game.state == "done":
            self.root.destroy()
        else:
            self.last = None
            self.draw(time.monotonic())

    def click(self, e):
        for x,y,w,h,key in self.boxes:
            if x<=e.x<x+w and y<=e.y<y+h:
                self.act(key)
                return

    def text(self,x,y,msg,size=15,color=WHITE,anchor="center"):
        self.canvas.create_text(x,y,text=msg,font=("Yu Gothic UI",-size,"bold"),fill=color,anchor=anchor)

    def rect(self,x,y,w,h,color):
        self.canvas.create_rectangle(x,y,x+w,y+h,fill=color,outline="")

    def picture(self,key,x,y):
        return self.canvas.create_image(x,y,image=self.images[key],anchor="nw")

    def button(self,x,y,w,h,key,title,active=False):
        self.rect(x,y,w,h,MINT if active else "#2b3b58")
        self.text(x+w//2,y+h//2,title,14,INK if active else WHITE)
        self.boxes.append((x,y,w,h,key))

    def draw(self, now):
        g=self.game
        s=g.state
        if self.last!=s:
            self.last=s
            self.boxes=[]
            self.canvas.delete("all")
            self.text(24,26,"SKY  LOOP",23,MINT,"w")
            self.text(165,26,"01   /   夕映えの浮島",15,MUTED,"w")
            self.text(778,26,f"勝利  {g.count:03}      LV  {1+g.xp:02}      宝箱  {g.gems:02}",17,WHITE,"e")
            self.picture("sky",0,52)
            self.bot=self.picture("bot",142,160)
            self.foe=self.picture("sprout",498,173)
            if s=="home":
                self.picture("home",18,68)
            if s=="close":
                self.button(600,393,124,42,"cancel","キャンセル")
            self.rect(0,321,800,51,"#1e2c48")
            self.text(400,346,MESSAGES[s],18)
            action=g.action()
            if action:
                self.picture(action,276,382)
                self.boxes.append((276,382,248,64,action))
            else:
                self.rect(212,408,376,12,"#33445f")
                self.bar=self.canvas.create_rectangle(212,408,212,420,fill=MINT,outline="")
            self.rect(0,458,800,70,"#101a30")
            if s=="close":
                self.text(400,493,"Esc で戻る　／　終了するボタンでウィンドウを閉じます",15,MUTED)
            else:
                for i,title in enumerate(("F1　基本","F2　周回","F3　起動・終了"),1):
                    self.button(14+(i-1)*140,474,132,38,str(i),title,g.mode==i)
                if s=="home" and g.mode!=1:
                    self.button(448,474,208,38,"skip","次戦　"+NEXT[g.next_index()]+"  ›")
                else:
                    self.text(549,493,"F5　リセット",14,MUTED)
                self.button(668,474,118,38,"exit","終了  ×")
        t=now-g.start
        attack=max(0,math.sin(t*6))**6 if s=="fight" else 0
        self.canvas.coords(self.bot,142+int(200*attack),160+round(3*math.sin(now*4)-24*attack))
        self.canvas.coords(self.foe,498+int(20*attack),174+round(5*math.sin(now*5)))
        if s in ("load","fight"):
            self.canvas.coords(self.bar,212,408,212+int(376*min(1,t/(3 if s=="load" else 4))),420)

    def frame(self):
        now=time.monotonic()
        self.game.tick(now)
        self.draw(now)
        self.root.after(33,self.frame)

if __name__ == "__main__":
    if sys.platform=="win32":
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    root=tk.Tk()
    app=App(root,int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1] in ("1","2","3") else 2)
    root.mainloop()

# SPDX-License-Identifier: MIT
# Copyright (c) 2026 SkyLoop contributors
# See LICENSE for the MIT License text.
