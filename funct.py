import math 
import random
import numpy as np
import cv2
FOV = math.radians(70)
MOVE_SPEED = 3.0
ENEMY_MOVE_SPEED = 1.5
ENEMY_STOP_DIST = 0.7	# 이 거리까지만 다가옴 (칸)
ROT_SPEED = 2.0
IMAGE_DIR = r'./images/'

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

class Enemy :
	def __init__(self) :
		self.x = -1
		self.y = -1
		self.update_count = 0
		self.dx = 1
		self.dy = 1

	def rand_enemy_pos_init(self) :
		while True :
			y = random.randrange(3,len(worldmap)-2)
			x = random.randrange(3,len(worldmap[0]-2))
			if (worldmap[y][x] == 0) :
				self.y, self.x = y,x
				break
				
	def enemy_pos(self) :
		print(self.x, self.y)
		return self.y, self.x
	
	def update(self, world, player, dt) :
		dx, dy = player.x - self.x, player.y - self.y
		dist = math.hypot(dx, dy)
		if dist < ENEMY_STOP_DIST :	
			return
		
		self.dx = dx / dist * ENEMY_MOVE_SPEED * dt
		self.dy = dy / dist * ENEMY_MOVE_SPEED * dt
		if world[int(self.y)][int(self.x+self.dx)] == 0 :
			self.x += self.dx
		if world[int(self.y+self.dy)][int(self.x)] == 0 :
			self.y += self.dy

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

class Renderer:
	def __init__(self, W, H):
		self.W = W
		self.H = H
		self.half = math.tan(FOV / 2)
		self.frame = np.zeros((H, W, 3), dtype=np.uint8)
		self.wallcolors = [[0, 0, 0], [130, 130, 140], [90, 120, 170], [140, 90, 50], [210, 170, 60]]
		self.enemyimg=cv2.imread(IMAGE_DIR+'enemy.png',cv2.IMREAD_UNCHANGED)
		

	def render(self, world, player,enemy):
		cos, sin = math.cos(player.angle), math.sin(player.angle)
		self.frame[:self.H // 2] = (60, 60, 60)       # 천장
		self.frame[self.H // 2:] = (110, 110, 110)    # 바닥
		closewallbuf=[0]*self.W

		for x in range(self.W):
			cam = 2 * x / self.W - 1
			rx = cos - sin * self.half * cam
			ry = sin + cos * self.half * cam
			t, wall= cast_ray(world, player.x, player.y, rx, ry) 
			closewallbuf[x] = t
			h=int(self.H//t)
			top = max(0,self.H//2-h//2) 
			bottom = min(self.H,self.H//2+h//2)
			self.frame[top:bottom,x] = self.wallcolors[wall]

		dx, dy = enemy.x - player.x, enemy.y - player.y
		depth = dx*cos + dy * sin
		side = -dx*sin + dy*cos 
		if depth > 0.2:
			ih, iw = self.enemyimg.shape[:2]
			size = int(self.H / depth*1.2)
			width = max(1,size*iw//ih)
			center = int(self.W/2 * (1 + side / (depth * self.half)))

			top = max(0, self.H//2 - size//2)
			bottom = min(self.H, self.H//2 + size//2)

			enemyxmin = max(0, center - width//2)
			enemyxmax = min(self.W, center + width//2)
			enemyleft = center-width//2
			h0 = self.H//2 - size//2

			if enemyxmin < enemyxmax :
				enemyimg = cv2.resize(self.enemyimg,(width,size),interpolation=cv2.INTER_NEAREST)
				for x in range(enemyxmin, enemyxmax):
					if depth < closewallbuf[x]:
						line = enemyimg[top-h0:bottom-h0, x-enemyleft]
						mask = line[:, 3] != 0
						self.frame[top:bottom, x][mask] = line[mask, :3]

def cast_ray(world, px, py, rx, ry):
	col, row = int(px), int(py)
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
	img=cv2.imread(IMAGE_DIR+'enemy.png',cv2.IMREAD_UNCHANGED)
	print(img[100,100,3])
	enemy = Enemy() 
	print(enemy.y,enemy.x)