import math 
import numpy as np

FOV = math.radians(70)
MOVE_SPEED = 3.0
ROT_SPEED = 2.0

class Player :
	def __init__(self) :
		self.y = 3.5
		self.x = 2.5
		self.angle = 0.0 # left is - right is +
	def update(self, world, forward, side, turn, dt) :
		self.angle += turn * ROT_SPEED * dt
		cos, sin = math.cos(self.angle), math.sin(self.angle)
		dx = (cos*forward-sin*side)* dt * MOVE_SPEED
		dy = (sin*forward + cos*side) * dt * MOVE_SPEED
		if world[int(self.y)][int(self.x+dx)] == 0 :
			self.x += dx
		if world[int(self.y+dy)][int(self.x)] == 0 :
			self.y += dy

class Renderer:
	def __init__(self, W, H):
		self.W = W
		self.H = H
		self.half = math.tan(FOV / 2)
		self.frame = np.zeros((H, W, 3), dtype=np.uint8)
		self.wallcolors = [[0, 0, 0], [130, 130, 140], [90, 120, 170], [140, 90, 50], [210, 170, 60]]

	def render(self, world, player):
		cos, sin = math.cos(player.angle), math.sin(player.angle)
		self.frame[:self.H // 2] = (60, 60, 60)       # 천장
		self.frame[self.H // 2:] = (110, 110, 110)    # 바닥
		for x in range(self.W):
			cam = 2 * x / self.W - 1
			rx = cos - sin * self.half * cam
			ry = sin + cos * self.half * cam
			t, wall = cast_lay(world, player.x, player.y, rx, ry) 
			
			h=int(self.H/t)
			top = max(0,self.H//2-h//2)
			bottom = min(self.H,self.H//2+h//2)
			self.frame[top:bottom,x] = self.wallcolors[wall]
		return self.frame

worldmap = np.array([
	[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
	[1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
	[1, 0, 0, 0, 0, 0, 1, 0, 0, 2, 0, 0, 2, 0, 0, 1],
	[1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
	[1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
	[1, 1, 1, 0, 1, 1, 1, 0, 0, 2, 0, 0, 2, 0, 0, 1],
	[1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
	[1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1],
	[1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
	[1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
	[3, 3, 3, 0, 3, 3, 3, 3, 4, 4, 4, 0, 4, 4, 4, 4],
	[3, 0, 0, 0, 0, 0, 0, 3, 4, 0, 0, 0, 0, 0, 0, 4],
	[3, 0, 0, 0, 0, 0, 0, 3, 4, 0, 0, 0, 0, 0, 0, 4],
	[3, 0, 3, 3, 0, 0, 0, 3, 4, 0, 0, 4, 4, 0, 0, 4],
	[3, 0, 0, 0, 0, 0, 0, 3, 4, 0, 0, 0, 0, 0, 0, 4],
	[3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4],
])

def cast_lay(world, px, py, rx, ry):
	for i in range(100*len(world)+1) :
		t=0.01*i
		if world[int(py+ry*t)][int(px+rx*t)] != 0:
			return t, world[int(py+ry*t)][int(px+rx*t)]

if __name__ == '__main__':
	print(len(worldmap))  