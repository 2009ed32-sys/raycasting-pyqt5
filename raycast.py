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
			t, wall = cast_ray(world, player.x, player.y, rx, ry) 
			
			h=int(self.H//t)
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

def cast_ray(world, px, py, rx, ry):
	col, row = int(px), int(py)		# 지금 있는 칸

	delta_x = abs(1/rx) if rx != 0 else math.inf
	delta_y = abs(1/ry) if ry != 0 else math.inf

	if rx > 0 :
		step_x, next_x = 1, (col+1-px)*delta_x
	elif rx < 0 :
		step_x, next_x = -1, (px-col)*delta_x
	else :
		step_x, next_x = 0, math.inf

	if ry > 0 :
		step_y, next_y = 1, (row+1-py)*delta_y
	elif ry < 0 :
		step_y, next_y = -1, (py-row)*delta_y
	else :	
		step_y, next_y = 0, math.inf

	while True :
		if next_x < next_y :
			t = next_x
			col += step_x
			next_x += delta_x
		else :	
			t = next_y
			row += step_y
			next_y += delta_y

		if world[row][col] != 0 :
			return max(t, 0.0001), world[row][col]	# t가 0이면 render에서 0으로 나누게 됨

if __name__ == '__main__':
	print(len(worldmap))  