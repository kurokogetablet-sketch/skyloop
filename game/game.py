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

GOLD = "#ffda82"
CREAM = "#fff5d6"
BG = "#0b1229"
PANEL = "#192b4d"
W, H = 832, 592

class App:
    def __init__(self, root, mode):
        self.root = root
        root.title(TITLE)
        root.resizable(False,False)
        self.canvas = tk.Canvas(root,width=W,height=H,bg=BG,highlightthickness=0,bd=0)
        self.canvas.pack()
        self.images = {}
        for name in ("sky","bot","sprout","logo","heart","blade","chest"):
            self.images[name] = tk.PhotoImage(file=str(BASE/"art"/(name+".png")))
        for name in ("home","battle_start","levelup","event","result","close"):
            self.images[name] = tk.PhotoImage(file=str(BASE/(name+".png")))
        self.images["portrait"] = self.images["bot"].subsample(2,2)
        root.iconphoto(True,self.images["bot"])
        self.game = Game(mode,time.monotonic())
        self.last = None
        self.sound = False
        self.strike = -1
        self.boxes = []
        root.protocol("WM_DELETE_WINDOW",lambda:self.act("exit"))
        root.bind("<Escape>",lambda e:self.act("cancel" if self.game.state=="close" else "exit"))
        for n in "123":
            root.bind("<F"+n+">",lambda e,key=n:self.act(key))
        root.bind("<F5>",lambda e:self.act(str(self.game.mode)))
        root.bind("<KeyPress-m>",lambda e:self.act("sound"))
        root.bind("<Return>",lambda e:self.confirm())
        self.canvas.bind("<Button-1>",self.click)
        self.canvas.bind("<Motion>",self.hover)
        self.frame()

    def confirm(self):
        action=self.game.action()
        if action and action!="close":
            self.act(action)

    def play(self,name):
        if self.sound and sys.platform=="win32":
            import winsound
            try:
                winsound.PlaySound(str(BASE/"art"/(name+".wav")),
                    winsound.SND_FILENAME|winsound.SND_ASYNC|winsound.SND_NODEFAULT)
            except RuntimeError:
                self.sound=False

    def act(self, key):
        if key=="sound":
            self.sound=not self.sound
        else:
            self.game.act(key,time.monotonic())
        if self.game.state=="done":
            self.root.destroy()
            return
        if key=="battle_start":
            self.strike=-1
        self.play("select")
        self.last=None
        self.draw(time.monotonic())

    def target(self,e):
        for x,y,w,h,key in self.boxes:
            if x<=e.x<x+w and y<=e.y<y+h:
                return key

    def click(self,e):
        key=self.target(e)
        if key:
            self.act(key)

    def hover(self,e):
        self.canvas.configure(cursor="hand2" if self.target(e) else "")

    def text(self,x,y,msg,size=15,color=CREAM,anchor="center"):
        return self.canvas.create_text(x,y,text=msg,font=("Yu Gothic UI",-size,"bold"),fill=color,anchor=anchor)

    def rect(self,x,y,w,h,color):
        return self.canvas.create_rectangle(x,y,x+w,y+h,fill=color,outline="")

    def picture(self,key,x,y):
        return self.canvas.create_image(x,y,image=self.images[key],anchor="nw")

    def panel(self,x,y,w,h):
        for inset,c in [(0,"#f0d59d"),(2,BG),(5,"#8291ac"),(6,PANEL)]:
            self.rect(x+inset,y+inset,w-2*inset,h-2*inset,c)

    def button(self,x,y,w,h,key,label,active=False):
        self.rect(x,y,w,h,GOLD if active else "#586889")
        self.rect(x+2,y+2,w-4,h-4,"#46425b" if active else "#22375c")
        self.text(x+w//2,y+h//2,label,15,GOLD if active else CREAM)
        self.boxes.append((x,y,w,h,key))

    def layout(self):
        g=self.game
        s=g.state
        self.last=s
        self.boxes=[]
        self.canvas.delete("all")
        self.panel(9,9,814,334)
        self.picture("sky",16,16)
        self.picture("logo",257,30)
        if s!="fight":
            self.rect(337,96,158,28,BG)
            self.text(416,110,"夕 映 え の 浮 島",16,GOLD)
        if s=="home":
            self.picture("home",28,28)
        self.button(696,28,106,36,"sound","♪  音 ON" if self.sound else "♪  音 OFF",self.sound)
        self.bot=self.picture("bot",158,120)
        self.foe=self.picture("sprout",514,138)
        self.damage_bg=self.text(605,116,"",26,BG)
        self.damage=self.text(603,114,"",26,"#fffadb")
        self.sparks=[self.rect(0,0,0,0,c) for c in (GOLD,GOLD,CREAM,CREAM,CREAM)]
        self.rect(16,287,800,49,"#101d37")
        self.text(38,311,"◆  はじまりの草原",16,GOLD,"w")
        for x,key,title,v in [(338,"blade","勝利",f"{g.count:03}"),
                              (499,"heart","LV",f"{g.xp+1:02}"),
                              (646,"chest","宝箱",f"{g.gems:02}")]:
            self.picture(key,x,299)
            self.text(x+34,311,title,16,CREAM,"w")
            self.text(x+82,311,v,20,GOLD,"w")
        self.panel(9,352,280,148)
        self.panel(298,352,525,148)
        self.text(149,378,"◆　コマンド　◆",15,GOLD)
        action=g.action()
        if action:
            self.picture(action,27,394)
            self.boxes.append((27,394,244,60,action))
            self.text(149,474,"クリックで決定" if s=="close" else "クリック  ／  Enter",13,MUTED)
        else:
            self.text(149,415,"読み込み中…" if s=="load" else "自動戦闘中",19,MINT)
            self.rect(32,444,234,14,BG)
            self.bar=self.rect(35,447,1,8,MINT)
        self.picture("portrait",323,399)
        self.text(410,383,"旅の相棒",16,GOLD,"w")
        messages={
            "load":("浮島への航路を確認中…","もうすぐ着くよ。"),
            "home":("草原の番人が現れた！","「戦闘開始」で僕に任せて。"),
            "fight":("今だ！　草原の番人に連続攻撃！","戦闘が終わるまで少し待ってね。"),
            "levelup":("レベルアップ！　強くなったよ。","左のボタンで次の画面へ進もう。"),
            "event":("草むらの奥に宝箱を発見！","「イベント」を押して受け取ろう。"),
            "result":("やった、勝ったよ！","「戦闘結果」を押してホームに戻ろう。"),
            "close":("ゲームを終了しますか？","閉じると、勝利数やレベルはリセットされます。")
        }
        line1,line2=messages[s]
        if s=="home" and g.count:
            line1=f"{g.count} 戦目、おつかれさま！"
            line2=["次の周回はPythonに任せてみる？","もう１戦、行ってみる？",
                   "次は何が出るかな？","もう１戦で４勝だよ。"][g.count%4]
            if g.count>3:
                line2="次の周回はPythonに任せてみる？"
        self.text(410,418,line1,18,CREAM,"w")
        self.text(410,455,line2,16,CREAM,"w")
        if s=="close":
            self.button(577,514,245,45,"cancel","キャンセル  ／  Esc")
            self.text(29,536,"続けるときはキャンセルを選んでね。",16,MUTED,"w")
        else:
            for i,label in enumerate(("F1　基本","F2　周回","F3　起動・終了"),1):
                self.button(9+(i-1)*149,512,141,44,str(i),label,g.mode==i)
            if s=="home" and g.mode!=1:
                self.button(456,512,232,44,"skip","次戦　"+NEXT[g.next_index()]+"  ▶")
            else:
                self.text(572,534,"◆　SKY LOOP　◆",14,MUTED)
            self.button(696,512,127,44,"exit","終了  ×")
        self.text(12,575,"F5　リセット　　 M　効果音　　 Esc　終了確認・戻る",13,MUTED,"w")
        self.text(818,575,"SkyLoop  /  RPG版",13,MUTED,"e")

    def draw(self,now):
        s=self.game.state
        if self.last!=s:
            if self.last=="fight":
                self.play("victory")
            self.layout()
        t=max(0,now-self.game.start)
        beat=t%1
        attack=0
        recoil=0
        if s=="fight":
            attack=max(0,1-abs(beat-.50)/.34)**.75
            recoil=max(0,1-abs(beat-.58)/.13)
            if beat>=.5 and self.strike!=int(t):
                self.play("hit")
                self.strike=int(t)
            hit = "-12" if .5<=beat<.9 else ""
            for item,offset in [(self.damage_bg,3),(self.damage,0)]:
                self.canvas.itemconfigure(item,text=hit)
                self.canvas.coords(item,601+offset,123+offset-int(80*(beat-.5)))
            for item,box in zip(self.sparks,[(514,166,521,208),(497,184,539,191),
                                             (511,180,524,195),(497,164,503,170),
                                             (536,201,542,207)]):
                self.canvas.coords(item,*(box if .46<=beat<.66 else (0,0,0,0)))
        self.canvas.coords(self.bot,158+round(238*attack),121+round(3*math.sin(now*4)-24*attack))
        self.canvas.coords(self.foe,514+round(27*recoil),138+round(4*math.sin(now*5)))
        if s in ("load","fight"):
            self.canvas.coords(self.bar,35,447,35+int(228*min(1,t/(3 if s=="load" else 4))),455)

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
