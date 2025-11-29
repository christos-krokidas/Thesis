import gen_alg_v6
import numpy as np
from pathlib import Path
import random

POP_SIZE = 100
GENERATIONS = 1000
CHROM_SIZE = 72
N = 3
M = 2 
T = 12

pop_file = open('FULLSEED.txt', 'r')
dem_file = open('FULLDEMANDS.txt', 'r')
hold_file = open('FULLHOLD.txt', 'r')
back_file = open('FULLBACKLOG.txt', 'r')

global seed_population 
global demands 
global holding_cost 
global backlogging_cost

seed_population = []  # Define your seed population
demands = []          # Define your demands list
holding_cost = 0       # Define your holding cost
backlogging_cost = 0   # Define your backlogging cost


def createFullSeedPop():
    file_path = Path("C:\\Users\\chris\\OneDrive\\Υπολογιστής\\diplomatiki\\FULLSEED.txt")
    file = None
    if file_path.exists():
        print("File exists.")
        file = open('FULLSEED.txt', 'a')
    else:
        print("File does not exist.")
        file = open('FULLSEED.txt', 'w')
        
    for _ in range(50):
        population = [[random.randint(0, 1) for _ in range(CHROM_SIZE)] for k in range(POP_SIZE)]
        for ind in population:
            for i in range(6):      #put 1 in the first 6 elements of each individual
                ind[i] = 1
        #file = open('FULLSEED.txt', 'w')
        for i in range (len(population)):
            file.write(str(population[i])+"\n")
    file.close()

    
def generateFullDemands():
    
    file_path = Path("C:\\Users\\chris\\OneDrive\\Υπολογιστής\\diplomatiki\\FULLDEMANDS.txt")
    file = None
    if file_path.exists():
        print("File exists.")
        file = open('FULLDEMANDS.txt', 'a')
    else:
        print("File does not exist.")
        file = open('FULLDEMANDS.txt', 'w')
    
    for _ in range(50):
        mean = 100
        std = 20
        dem = np.random.normal(mean, std, (N*M*T))        
        demands = np.array(dem)
        #file = open('FULLDEMANDS.txt', 'w')
        for i in range(len(demands)):
            if (demands[i]<0):
                demands[i] = abs(demands[i])
            if (demands[i] > 160):
                demands[i] = 160
            demands[i] = round(demands[i],0)
            file.write(str(demands[i])+"\n")
    file.close()
    

def generateFullHoldingCost():
    
    file_path = Path("C:\\Users\\chris\\OneDrive\\Υπολογιστής\\diplomatiki\\FULLHOLD.txt")
    file = None
    if file_path.exists():
        print("File exists.")
        file = open('FULLHOLD.txt', 'a')
    else:
        print("File does not exist.")
        file = open('FULLHOLD.txt', 'w')
    
    for _ in range(50):
        holdingCost = random.uniform(0.1, 0.5)
        #file = open('FULLHOLD.txt', 'w')
        file.write(str(holdingCost)+"\n")
    file.close()
    
    
def generateFullBackloggingCost():
    
    file_path = Path("C:\\Users\\chris\\OneDrive\\Υπολογιστής\\diplomatiki\\FULLBACKLOG.txt")
    file = None
    if file_path.exists():
        print("File exists.")
        file = open('FULLBACKLOG.txt', 'a')
    else:
        print("File does not exist.")
        file = open('FULLBACKLOG.txt', 'w')
    
    for _ in range(50):
        backloggingCost = random.uniform(2.0, 6.0)
        #file = open('FULLBACKLOG.txt', 'w')
        file.write(str(backloggingCost)+"\n")
    file.close()
  
def readPop(pop):
    global seed_population
    pop_file.seek(pop_file.tell())
    for _ in range(pop):
        line = pop_file.readline().strip().replace('[', '').replace(']', '').split(", ")
        stripped_line = [int(x) for x in line]
        seed_population.append(stripped_line)
    #print(seed_population)   
    
def readData(): 
    global demands 
    global holding_cost 
    global backlogging_cost
    dem_file.seek(dem_file.tell())
    for _ in range(72):
        line = float(dem_file.readline())
        demands.append(line)
    #print(demands)
    hold_file.seek(hold_file.tell())
    holding_cost = float(hold_file.readline())
    #print(holding_cost)
    back_file.seek(back_file.tell())
    backlogging_cost = float(back_file.readline())
    #print(backlogging_cost)
    
    

def experiment(selection,pop,gen):
    global seed_population 
    global demands 
    global holding_cost 
    global backlogging_cost
    gen_tuple = gen_alg_v6.genetic_algorithm(selection,pop,gen,seed_population,demands,holding_cost,backlogging_cost)
    return gen_tuple


def scenario(scenario_counter):
    global seed_population 
    global demands 
    out_file = open("out_S"+str(scenario_counter), 'w')
    readPop(100)
    readData()
    #for i in range(3):
        #print("iteration:",i)
        #result = experiment("rws",50,2000)
        #out_file.write(str(result)+"\n")
    #out_file.write("**********\n")
    #for i in range(3):
        #print("iteration:",i)
        #result = experiment("ts",50,2000)
        #out_file.write(str(result)+"\n")
    #out_file.write("**********\n")
    #readPop(50)
    #for i in range(3):
        #print("iteration:",i)
        #result = experiment("rws",100,1000)
        #out_file.write(str(result)+"\n")
    #out_file.write("**********\n")
    for i in range(15):
        print("iteration:",i)
        result = experiment("ts",100,1000)
        out_file.write(str(result)+"\n")
    seed_population = []
    demands = []
    out_file.close()
    

def main():
    
    #createFullSeedPop()
    #generateFullDemands()
    #generateFullHoldingCost()
    #generateFullBackloggingCost()
    
 
    for counter in range(50):
        scenario(counter+1)

    
    pop_file.close()
    dem_file.close()
    hold_file.close()
    back_file.close()  

    

main()

