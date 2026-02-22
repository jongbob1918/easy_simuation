import pygame
import math
import numpy as np

# Define constants
d_width = 1290
d_height = 760
resolution = 5
black = (0, 0, 0)
white = (255, 255, 255)
red  = (255, 0, 0)
map_init = np.zeros((d_height // resolution, d_width // resolution))
map_init[100//resolution :200//resolution, 300//resolution:400//resolution] = 1
SCAN_DOT_SIZE = 2
ANGLE_MIN = 0
ANGLE_MAX = 2 * math.pi
ANGLE_INCREMENT = 2 * math.pi / 360

FPS = 60

def rotate_2d(point, theta):
    c, s = np.cos(theta), np.sin(theta)
    R = np.array([[c, s], [ -s, c]])
    rotated_matrix  = point @ R.T
    return rotated_matrix

def is_not_collided(x, y):
    if 0 < x < d_width and 0 < y < d_height and map_init[int(y // resolution), int(x // resolution)] == 0:
        return True
    else:
        return False
    
class LiDAR:
    def __init__(self):
        return 
    
    def detect_target(self, x, y, theta):
        no_target = True
        while no_target:  
            if is_not_collided(x, y) == False:
                no_target = False
                return x, y
            else:
                x += resolution * math.cos(theta)
                y += resolution * - math.sin(theta)

    def scan(self, x, y, theta):
        star_ang =  theta + ANGLE_MIN
        end_ang = theta + ANGLE_MAX
        ranges = []

        while star_ang <= end_ang : 
            tar_x, tar_y = self.detect_target(x, y, star_ang)
            tar_distance = math.sqrt((tar_x - x) ** 2 + (tar_y - y) ** 2)
            ranges.append(tar_distance)
            star_ang +=  ANGLE_INCREMENT
        
        return ranges  
    

class Robot:
    def __init__(self, x, y, theta):
        self.x = x
        self.y = y
        self.theta = theta
        self.robot_type = "box" # circle, box, triangle
        self.body_color = (125, 125, 125)
        self.body_size = 40
        self.heading_length = self.body_size *0.7
        self.heading_width = self.body_size // 5
        self.heading_color = (255, 0, 0)
        self.v_left_max = 2.0
        self.v_right_max = 2.0
        self.lidar  = LiDAR()

    def draw_robot(self, screen):
        h = self.heading_width
        w = self.heading_length
        points = [(w/2, -h/2), (w, -h/2), (w, h/2), (w/2, h/2)]
        rotated_matrix = rotate_2d(points, self.theta)
        translated_matrix = [(self.x + x, self.y + y) for x, y in rotated_matrix]
        pygame.draw.polygon(screen, self.heading_color, translated_matrix)
        
        if self.robot_type == "box":
            w = self.body_size
            h = self.body_size
            points = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
            rotated_matrix = rotate_2d(points, self.theta)
            translated_matrix = [(self.x + x, self.y + y) for x, y in rotated_matrix]
            pygame.draw.polygon(screen, self.body_color, translated_matrix)

        elif  self.robot_type == "triangle":
            w = self.body_size
            h = self.body_size * math.sqrt(3) / 2
            points = [(h * 2/3, 0), (-h * 1/3, -w / 2), (-h * 1/3, w / 2)]
            rotated_matrix = rotate_2d(points, self.theta)
            translated_matrix = [(self.x + x, self.y + y) for x, y in rotated_matrix]
            pygame.draw.polygon(screen, self.body_color, translated_matrix)

        elif self.robot_type == "circle":
            pygame.draw.circle(screen, self.body_color, (self.x, self.y), self.body_size // 2)

   

    def diff_drive(self, v_left, v_right):
        self.v = (v_left + v_right) / 2.0
        self.w = (v_right - v_left) / self.body_size
        self.theta += self.w * 0.5

    def update_position(self):
        x = self.x
        y = self.y
        x += self.v * math.cos(self.theta)
        y -= self.v * math.sin(self.theta)
        return x, y
    
    def move(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP]:
            self.diff_drive(self.v_left_max, self.v_right_max)
            x, y = self.update_position()
            if is_not_collided(x, y):
                self.x = x
                self.y = y

        if keys[pygame.K_DOWN]:
            self.diff_drive(-self.v_left_max, -self.v_right_max)
            x, y = self.update_position()
            if is_not_collided(x, y):
                self.x = x
                self.y = y

        if keys[pygame.K_LEFT]:
            self.diff_drive(-self.v_left_max, self.v_right_max)

        if keys[pygame.K_RIGHT] :
            self.diff_drive(self.v_left_max, -self.v_right_max)
    
    def scanning (self, screen):
        ranges = self.lidar.scan(self.x, self.y, self.theta)
        
        for idx, distance in enumerate(ranges):
            theta = self.theta + ANGLE_MIN + (idx * ANGLE_INCREMENT)
            tar_x = self.x  + distance * math.cos(theta)
            tar_y = self.y + distance * - math.sin(theta)
            pygame.draw.circle(screen, red, (tar_x, tar_y), SCAN_DOT_SIZE )

def update_map(screen):
    screen.fill(white)
    for i in range(map_init.shape[0]):
        for j in range(map_init.shape[1]):
            if map_init[i, j] == 1:
                pygame.draw.rect(screen, (black), (j * resolution, i * resolution, resolution, resolution))


def main():
    pos_x = 100
    pos_y = 100
    pos_theta = 0
    pygame.init()
    screen = pygame.display.set_mode((d_width, d_height))
    pygame.display.set_caption("Robot Simulation")
    running = True
    robot1 = Robot(pos_x, pos_y, pos_theta)
    clock = pygame.time.Clock()
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        update_map(screen)
        robot1.move()
        robot1.draw_robot(screen)
        robot1.scanning(screen)
        clock.tick(FPS)
        pygame.display.update()
    pygame.quit()


if __name__ == "__main__":
    main()