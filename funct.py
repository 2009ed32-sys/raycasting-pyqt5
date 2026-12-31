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
		self.get = 0
		self.die = 0

	def update(self, world, forward, side, turn, dt) :
		self.angle += turn * ROT_SPEED * dt
		cos, sin = math.cos(self.angle), math.sin(self.angle)
		dx = (cos*forward-sin*side)* dt * MOVE_SPEED
		dy = (sin*forward + cos*side) * dt * MOVE_SPEED
		if world[int(self.y)][int(self.x+dx)] <= 0 :
			self.x += dx
		if world[int(self.y+dy)][int(self.x)] <= 0 :
			self.y += dy
	def dieloc(self,enemy) :
		dx = self.x - enemy.x
		dy = self.y - enemy.y
		cos, sin = math.cos(self.angle), math.sin(self.angle)
		depth = abs(dx)*cos + abs(dy)*sin
		if depth < 0.5 :
			self.die = 1
		else : 
			self.die = 0

class GameObject :
	def __init__(self,dir,scale,dist) :
		self.x = -1
		self.y = -1
		self.scale = scale
		self.obj_player_dist = dist
		self.objimg = cv2.cvtColor(cv2.imread(IMAGE_DIR+dir,cv2.IMREAD_UNCHANGED),cv2.COLOR_BGRA2RGBA)
		self.get = 0

	def rand_obj_pos_init(self,player) :
		dist=self.bfs(worldmap,player)
		init_state = np.argwhere(dist==self.obj_player_dist)
		self.y,self.x = init_state[np.random.choice(len(init_state))]

	def obj_pos(self) :
		print(self.x, self.y)
		return self.y, self.x
	
	def obj_get(self, player) : 
		dist=self.bfs(worldmap,player)
		y,x = int(self.y), int(self.x)
		if dist[y,x] == 0 and self.get == 0:
			self.get = 1
			self.objimg=np.zeros((100, 100, 4), dtype=np.uint8)
			return 1
		return 0

	def bfs(self,world,player) :
		px = int(player.x)
		py = int(player.y)
		dist = np.full(world.shape, -1)
		dist[py,px] = 0
		for i in range(world.size):
			ys, xs = np.where(dist == i)        
			if len(ys) == 0:                    
				break
			for y, x in zip(ys, xs):
				for my, mx in ((0,1), (0,-1), (1,0), (-1,0)):
					ny, nx = y+my, x+mx
					if world[ny, nx] <= 0 and dist[ny, nx] == -1:
						dist[ny, nx] = i + 1
		return dist
	
class Enemy(GameObject):
	def __init__(self) :
		super().__init__("enemy.png",1,15)
		self.update_count = 0
		self.dx = 1
		self.dy = 1
		self.timer = 0
		self.is_enemy = 0

	def update(self, world, player, dt) :
		self.timer += dt
		if self.is_enemy :
			self.timer = 0

		if self.timer < 0.7 :
			return
		self.timer = 0
		dist=self.bfs(world,player)
		ey,ex=int(self.y),int(self.x)
		enemy_state = dist[ey,ex]
		if enemy_state <= 0:
			return
		next_state = np.argwhere(dist==int(enemy_state-1))
		if len(next_state) > 0 :
			cos, sin = math.cos(player.angle), math.sin(player.angle)
			hidden = []
			for y, x in next_state:
				dx, dy = x - player.x, y - player.y
				depth = dx*cos + dy*sin 
				side = -dx*sin + dy*cos 
				in_fov = depth > 0 and abs(side) < depth*math.tan(FOV/2) + 0.6
				if in_fov and cast_ray(world, player.x, player.y, dx, dy)[0] > 1:
					continue 
				hidden.append((y, x))

			if len(hidden) > 0:
				self.y, self.x = random.choice((hidden))

	def obj_get(self, player) : 
		dist=self.bfs(worldmap,player)
		y,x = int(self.y), int(self.x)
		if dist[y,x] == 0 and self.get == 0:
			self.get = 1
			return 1
		return 0

class Key(GameObject) :
	def __init__(self) :
		super().__init__("key.png",0.3,7)

class ClearPoint(GameObject) :
	def __init__(self) :
		super().__init__("tardis.png",0.9,12)

	def obj_get(self, player,key) : 
		dist=self.bfs(worldmap,player)
		y,x = int(self.y), int(self.x)
		if dist[y,x] == 0 and self.get == 0:
			if key.get : 
				self.objimg=np.zeros((100, 100, 4), dtype=np.uint8)
				self.get = 1
				return 1
			else : self.get = 0
		return 0
	
worldmap = np.array([
	[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
	[1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
	[1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
	[1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
	[1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
	[1, 1, 1, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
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
		self.wallcolors = [[0, 0, 0], [130, 130, 140], [90, 120, 170], [140, 90, 50], [210, 170, 60],[0, 0, 0]]

	def draw_obj(self, player, obj, closewallbuf):
		obj.is_enemy = 0                               # 매번 초기화
		cos, sin = math.cos(player.angle), math.sin(player.angle)
		dx, dy = obj.x - player.x, obj.y - player.y
		depth = dx*cos + dy*sin
		side = -dx*sin + dy*cos
		scale= obj.scale

		if depth <= 0.2:
			return

		ih, iw = obj.objimg.shape[:2]
		wall_h = int(self.H / depth)
		size = max(1, int(wall_h * scale))
		width = max(1, size*iw//ih)
		center = int(self.W/2 * (1 + side / (depth * self.half)))

		left = center - width//2
		h0 = self.H//2 + wall_h//2 - size
		top, bottom = max(0, h0), min(self.H, h0 + size)
		xmin, xmax = max(0, left), min(self.W, left + width)

		if xmin >= xmax or top >= bottom:
			return

		img = cv2.resize(obj.objimg, (width, size), interpolation=cv2.INTER_NEAREST)
		for x in range(xmin, xmax):
			if depth <= closewallbuf[x]:
				obj.is_enemy = 1
				line = img[top-h0:bottom-h0, x-left]
				mask = line[:, 3] != 0
				self.frame[top:bottom, x][mask] = line[mask, :3]

	def render(self, world, player,enemy,key,clearpoint):
		cos, sin = math.cos(player.angle), math.sin(player.angle)
		self.frame[:self.H // 2] = (60, 60, 60)       # 천장
		self.frame[self.H // 2:] = (110, 110, 110)    # 바닥
		closewallbuf=[0]*self.W
		enemy.is_enemy = 0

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

		self.draw_obj(player, enemy, closewallbuf)
		self.draw_obj(player, key, closewallbuf)
		self.draw_obj(player, clearpoint, closewallbuf)
			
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

		if world[row][col] > 0 :
			return max(t, 0.0001), world[row][col]	
		
if __name__ == '__main__':
	print(len(worldmap))
	img=cv2.imread(IMAGE_DIR+'enemy.png',cv2.IMREAD_UNCHANGED)
	print(img[100,100,3])
	enemy = Enemy() 
	print(enemy.y,enemy.x)