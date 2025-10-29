import pygame
import math
import numpy as np
import random as ran
pygame.init()



#settings
winx=1500
winy=900
friction=True
score=0

#imports and groups
display_surface=pygame.display.set_mode((winx,winy))
player_surf=pygame.transform.scale_by(pygame.image.load("images\player4.png"),0.04)
all_sprites=pygame.sprite.Group()
star_surf=pygame.image.load("images\star.png")
non_colliders=pygame.sprite.Group()
laser_surf=pygame.transform.scale_by(pygame.image.load("images\laser.png"),1)
asteroids=[
           pygame.transform.scale_by(pygame.image.load("images\\asteroid0.png"),0.11),
           pygame.transform.scale_by(pygame.image.load("images\\asteroid1.png"),0.07),
           pygame.transform.scale_by(pygame.image.load("images\\asteroid2.png"),0.05)
          ]
all_laser=pygame.sprite.Group()
all_asteroids=pygame.sprite.Group()
font=pygame.font.Font("images\\Oxanium-Bold.ttf",30)

class Mapping():
    def __init__(self):
        super().__init__()
        
    def map(self):
        if self.rect.bottom<=0 and self.direction.y<0:
            self.rect.top=winy
        if self.rect.top>=winy and self.direction.y>0:
            self.rect.bottom=0
        if self.rect.right<=0 and self.direction.x<0:
            self.rect.left=winx
        if self.rect.left>=winx and self.direction.x>0:
            self.rect.right=0
    
class Star(pygame.sprite.Sprite):
    def __init__(self, surf, pos, groups):
        super().__init__(groups)
        self.image=surf
        self.rect=self.image.get_frect(center=pos)

class Player(pygame.sprite.Sprite,Mapping):
    def __init__(self, groups, surf,pos):
        super().__init__(groups)
        self.origin_image=surf
        self.image=self.origin_image
        self.rect=self.image.get_frect(center=pos)
        self.key=0
        self.angular_direction=0
        self.angle=0
        self.radian=0
        self.acceleration_magnitude=0.0015 if friction else 0.001
        self.velocity=pygame.math.Vector2()
        self.laser_time=pygame.time.get_ticks()
        
        
    def rotation(self,dt):
        self.key=pygame.key.get_pressed()
        self.angular_direction= (int(self.key[pygame.K_LEFT])-int(self.key[pygame.K_RIGHT]))
        self.angle+=self.angular_direction*dt*0.22
        if self.angle<=-360 or self.angle>=360:
            self.angle=0
        old_center = self.rect.center
        self.image=pygame.transform.rotozoom(self.origin_image,self.angle,1)
        self.rect = self.image.get_frect(center=old_center)
        
    def move(self,dt):
        self.radian=(self.angle/180)*np.pi
        self.direction=pygame.math.Vector2((-math.sin(self.radian),-math.cos(self.radian))) 
        if self.key[pygame.K_w]:
         self.velocity+=self.direction*self.acceleration_magnitude*dt 
            
        if friction:
         self.velocity+=-self.velocity*0.015
        
        self.rect.center+=self.velocity*dt
        
        
    def shoot(self):
        self.total_time=pygame.time.get_ticks()
        
        self.just_key=pygame.key.get_just_pressed()
        if self.just_key[pygame.K_SPACE] and self.total_time-self.laser_time>150:
            Laser((all_sprites,all_laser),laser_surf,pos=self.rect.center,angle=self.angle,direction=self.direction)
            self.laser_time=pygame.time.get_ticks()
        if pygame.sprite.spritecollide(self,all_asteroids,True,pygame.sprite.collide_mask): self.kill()

            
    def update(self,dt):
        self.map()
        self.rotation(dt)
        self.move(dt)
        self.shoot()
        
for i in range(20):
    position=(ran.randint(0,winx),ran.randint(0,winy))
    Star(star_surf,position,non_colliders)

class Laser(pygame.sprite.Sprite,Mapping):
    def __init__(self, groups,surf, pos,angle,direction):
        super().__init__(groups)
        self.angle=angle
        self.direction=direction
        self.original_image=surf
        self.image=self.image=pygame.transform.rotate(self.original_image,self.angle)
        self.rect=self.image.get_frect(center=(pos+self.direction*50))
        self.speed=1
        self.lifetime=pygame.time.get_ticks()
        
    def shoot_mechanics(self,dt):
        self.rect.center+=self.direction*self.speed*dt
        if player.total_time-self.lifetime>600:
            self.kill()
            
    def update(self,dt):
        self.shoot_mechanics(dt)
        self.map()
        
class Asteroids(pygame.sprite.Sprite,Mapping):
    def __init__(self, groups,surf,pos,index):
        super().__init__(groups)
        self.index=index
        self.asteroids=surf
        self.original_image=self.asteroids[index]
        self.image=self.original_image
        self.rect=self.image.get_frect(center=pos)
        
        self.direction=pygame.math.Vector2((ran.uniform(-1,1),ran.uniform(-1,1)))
        self.speed=ran.uniform(0.17,0.23)
        self.angular_speed=ran.uniform(0.01,0.1)
        self.angular_direction=ran.choice((-1,1))
        self.angle=0
    
    def move(self,dt):
        self.angle+=self.angular_speed*self.angular_direction*dt
        old_center=self.rect.center
        self.image=pygame.transform.rotozoom(self.original_image,self.angle,1)
        self.rect=self.image.get_frect(center=old_center)
        self.rect.center+=self.direction*self.speed*dt
        
    def collisions(self):
        for asteroid in pygame.sprite.spritecollide(self,all_asteroids,False,pygame.sprite.collide_mask):
            if asteroid!=self:
                old_asteroid1=self.direction
                old_asteroid2=asteroid.direction
                self.direction=old_asteroid2
                asteroid.direction=old_asteroid1
                self.direction=self.direction.normalize()
                asteroid.direction=asteroid.direction.normalize()
                
        hit = pygame.sprite.spritecollide(self,all_laser,True,pygame.sprite.collide_mask)     
        
        if hit and self.index==0:
            global score
            for i in range(2):
                position=(self.rect.centerx+ran.randint(-80,80),self.rect.centery+ran.randint(-80,80))
                Asteroids((all_sprites,all_asteroids),asteroids,position,index=1)
            self.kill()   
            score+=100          
        if hit and self.index==1:  
            for i in range(2):
                position=(self.rect.centerx+ran.randint(-80,80),self.rect.centery+ran.randint(-80,80))
                Asteroids((all_sprites,all_asteroids),asteroids,position,2)      
            self.kill()
            score+=200
        if hit and self.index==2:
             self.kill()  
             score+=300
        
        
              
    def update(self,dt):
        self.move(dt)
        self.map()
        self.collisions()
  
 
            

player=Player(all_sprites,player_surf,(500,500))
class Game():
    def __init__(self,surf):
        self.display_surface=surf
        self.running=True
        self.clock=pygame.time.Clock()
        self.round=0
         
    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type==pygame.QUIT:
                    self.running=False
                    
            dt=self.clock.tick(60)        
            
            if len(all_asteroids)==0:
                self.round+=1
                for i in range(self.round):
                  position=(ran.randint(0,winx),ran.randint(0,300))
                  Asteroids((all_sprites,all_asteroids),asteroids,position,0)
            
                  
            self.display_surface.fill((1,1,1))
            non_colliders.draw(self.display_surface)
            
            all_sprites.update(dt)
            all_sprites.draw(self.display_surface)
            score_surface=font.render(str(score),True, (250,250,250), None)
            score_rect=score_surface.get_frect(center=(200,50))
            self.display_surface.blit(score_surface,score_rect)
            pygame.display.update()
            
Game(display_surface).run()