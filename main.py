import pygame
import random

pygame.init()
screen = pygame.display.set_mode((800, 600))
clock = pygame.time.Clock()
clockSpeed = 60
running = True

resetCounter = 3
frameCounter = 0
score = 0
pixelSize = 25
gameState = "start"

windowSize = pygame.display.get_window_size()
levelSizeX = int(windowSize[0] / pixelSize)
levelSizeY = int(windowSize[1] / pixelSize) -1

def randomCoord(xMax, yMax, xMin = 0, yMin = 0):
    #return a tuple of two random numbers with values in range of input parameters
    x = int( (random.random()*1000 % (xMax-xMin+1) ) + xMin)
    y = int( (random.random()*1000 % (yMax-yMin+1) ) + yMin)
    return [x,y]

def printText(text,colour,x = -1, y = -1):
    # if x/y = -1 then print to center
    font = pygame.font.SysFont("",30)
    textSurface = font.render(text,0,colour)
    if x == -1:
        x = windowSize[0]/2 - textSurface.get_size()[0]/2
    if y == -1:
        y = windowSize[1]/2 - textSurface.get_size()[1]/2
    screen.blit(textSurface,(x,y))



class Player:
    def __init__(self,startingSize):
        #Assign front of snake to random position within level borders
        self.position = [randomCoord(levelSizeX-10,levelSizeY-10,5,5)]
        #Build out rest of the snake from the front position
        for segment in range(startingSize-1):
            self.position.append([self.position[-1][0]-1,self.position[-1][1]])
        #default movement direction
        self.direction = [1,0]

    def move(self):
        #Snake moves by adding a new segment to the front and removing a segment from the rear
        #The new front segment is positioned based on the current movement direction
        self.position.insert(0,[self.position[0][0] + self.direction[0], self.position[0][1] + self.direction[1]])
        self.position.pop(-1)

    def grow(self):
        self.position.append([self.position[-1][0],self.position[-1][1]])

class Food:
    def __init__(self):
        #Spawn food object within exclusive range of level borders
        self.position = randomCoord(levelSizeX-2,levelSizeY-2,1,2)

player = Player(3)
food = Food()
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill("black")
    pygame.draw.rect(screen,"white",(0,0,levelSizeX*pixelSize,pixelSize))
    pygame.draw.rect(screen, "white", (0, pixelSize, levelSizeX*pixelSize,levelSizeY*pixelSize), pixelSize)
    printText(f"Score: {score}","black",-1,5)

    for count, segment in enumerate(player.position):
        if count == 0:
            pygame.draw.rect(screen, "orange", (segment[0] * pixelSize, segment[1] * pixelSize, pixelSize, pixelSize))
        else:
            pygame.draw.rect(screen, "red", (segment[0] * pixelSize, segment[1] * pixelSize, pixelSize, pixelSize))

    pygame.draw.rect(screen, "green",(food.position[0] * pixelSize, food.position[1] * pixelSize, pixelSize, pixelSize))

    if gameState == "start":
        printText("Welcome to Snake!","purple",-1,100)
        printText("Press enter to start.", "purple", -1, 130)
        printText("Use W,A,S,D to control movements", "purple", -1, 160)
        key = pygame.key.get_pressed()
        if key[pygame.K_RETURN]:
            gameState = "game"

    if gameState == "game":

        key = pygame.key.get_pressed()
        #Checks the position of the segment behind the front of the snake
        #So the player does not intersect themselves by going backwards
        if key[pygame.K_w] and player.position[1][1] >= player.position[0][1]:
            player.direction = [0, -1]
        if key[pygame.K_s] and player.position[1][1] <= player.position[0][1]:
            player.direction = [0, 1]
        if key[pygame.K_a] and player.position[1][0] >= player.position[0][0]:
            player.direction = [-1, 0]
        if key[pygame.K_d] and player.position[1][0] <= player.position[0][0]:
            player.direction = [1, 0]

        #Runs game processes at a slower rate than the actual framerate
        #This is done so input is processed at the full framerate while slowing the actual game speed
        #Otherwise the snake would move too fast or the input would be laggy
        if frameCounter >= 20:
            frameCounter = 0
            player.move()

            #Check if the snake is touching itself
            #This is done by seeing if the front of the snake has an equal position to any of its segments
            for count, segment in enumerate(player.position):
                #Avoid checking if the front of the snake exists at its own position
                if count == 0:
                    continue
                if (player.position[0][0] == segment[0] and player.position[0][1] == segment[1]):
                    gameState = "lose"
                    frameCounter = 3

            #Check if the snake is touching the level borders
            if player.position[0][0] <= 0 or player.position[0][0] >= levelSizeX - 1 or player.position[0][1] <= 1 or player.position[0][1] >= levelSizeY:
                gameState = "lose"
                frameCounter = 3

            #Check if the snake is touching a food object
            if player.position[0][0] == food.position[0] and player.position[0][1] == food.position[1]:
                score += 1
                clockSpeed += 10
                player.grow()
                test = False
                while test == False:
                    food = Food()
                    test = True
                    for segment in player.position:
                        if segment[0] == food.position[0] and segment[1] == food.position[1]:
                            test = False


    if gameState == "lose":
        clockSpeed = 60
        printText(f"You lost, restarting in {resetCounter}","purple")
        if frameCounter >= 60:
            frameCounter = 0
            resetCounter -= 1
        if resetCounter == 0:
            player = Player(3)
            food = Food()
            score = 0
            resetCounter = 3
            gameState = "start"

    frameCounter += 1
    pygame.display.flip()
    clock.tick(clockSpeed)