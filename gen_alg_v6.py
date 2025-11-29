import random
import sys
import numpy as np


N = 3       # number of retailers
M = 2       # number of suppliers/products
T = 12      # number of time periods
W = 1500        # maximum vehicle capacity
POP_SIZE = None       # population size
CHROM_SIZE = N * M * T
population = []
individual = []
fitness_values = []
demands = []
parents = []
GENERATIONS = None
c = 0.5     # crossover rate
m = 0.1     #mutation rate
holdingCost = 0
backloggingCost = 0
file1 = open('hold.txt', 'r')
file2 = open('backlog.txt', 'r')
penalty1 = 0
penalty2 = 0

    
def createSeedPop():
    population = [[random.randint(0, 1) for _ in range(CHROM_SIZE)] for k in range(POP_SIZE)]
    for ind in population:
        for i in range(6):      #put 1 in the first 6 elements of each individual
            ind[i] = 1
    file = open('seed.txt', 'w')
    for i in range (len(population)):
        file.write(str(population[i])+"\n")
    file.close()
    return population


    
def generateDemands():
    mean = 100
    std = 20
    dem = np.random.normal(mean, std, (N*M*T))        
    demands = np.array(dem)
    file = open('demands.txt', 'w')
    for i in range(len(demands)):
        if (demands[i]<0):
            demands[i] = abs(demands[i])
        if (demands[i] > 160):
            demands[i] = 160
        demands[i] = round(demands[i],0)
        file.write(str(demands[i])+"\n")
    file.close()
    return demands


def generateHoldingCost():
    holdingCost = random.uniform(0.1, 0.5)
    file = open('hold.txt', 'w')
    file.write(str(holdingCost))
    file.close()
    return holdingCost



def generateBackloggingCost():
    backloggingCost = random.uniform(2.0, 6.0)
    file = open('backlog.txt', 'w')
    file.write(str(backloggingCost))
    file.close()
    return backloggingCost

    

def calculateOnHandInventory(i, j, t, demands):
    if (t == 0):
        return 0
    a = calculateOnHandInventory(i, j, t-1, demands) + calculateOrderQuantity(i, j, t, demands)
    b = demands[T*M*(i-1) + T*(j-1) + t] - calculateBacklogging(i, j, t-1, demands)
    c = a - b
    return max(0, c)

def calculateBacklogging(i, j, t, demands):
    if (t == 0):
        return 0
    a = calculateOnHandInventory(i, j, t-1, demands) + calculateOrderQuantity(i, j, t, demands)
    b = demands[T*M*(i-1) + T*(j-1) + t] - calculateBacklogging(i, j, t-1, demands)
    c = a - b
    return -min(0, c)

def calculateOrderQuantity(i, j, t, demands):
    global individual
    if individual[T*M*(i-1) + T*(j-1) + t] == 0:     # t begins with 0 or 1? skip terms?
        return 0
    else:
        index = (T*M*(i-1) + T*(j-1) + t) + 1
        total_demand = demands[index-1]
        if (index > 71):
            return total_demand
        while individual[index] == 0: 
            total_demand += demands[index]
            index += 1
            if (index > 71):
                return total_demand
        return total_demand
     
def calculateQj(j,t,demands):           # for specific supplier/time?
    global penalty1
    penalty1 = 0
    Qj = 0
    for i in range(1,N):
        Qj += calculateOrderQuantity(i,j,t,demands)
    if Qj > W:     
        penalty1 = Qj - W
    return Qj
         
def calculateQi(i,t,demands):
    global penalty2
    penalty2 = 0
    Qi = 0
    for j in range(1,M):
        Qi += calculateOrderQuantity(i,j,t,demands)
    if Qi > W:
        penalty2 = Qi - W    
    return Qi
                  
def transportationCostSW(j,t,demands):             # cost from supplier to warehouse
    global W
    Qj = calculateQj(j,t,demands)
    if Qj == 0:
        return 0
    elif 0 < Qj and Qj <= 96:
        return 15 + 4 * (Qj)
    elif 96 < Qj and Qj <= 192:
        return 15 + 3.5 * (Qj)
    elif 192 < Qj and Qj <= 288:
        return 15 + 3 * (Qj)
    elif 288 < Qj and Qj <= 384:
        return 15 + 2.5 * (Qj)     
    else:
        return 15 + 2 * (Qj)   

def transportationCostWR(i,t,demands):          #cost from warehouse to retailer
    Qi = calculateQi(i,t,demands)
    if Qi == 0:
        return 0
    elif 0 < Qi and Qi <= 64:
        return 15 + 4 * (Qi)
    elif 64 < Qi and Qi <= 128:
        return 15 + 3.5 * (Qi)
    elif 128 < Qi and Qi <= 192:
        return 15 + 3 * (Qi)
    elif 192 < Qi and Qi <= 256:
        return 15 + 2.5 * (Qi)     
    else:
        return 15 + 2 * (Qi)

def calculateFitness():
    
    global demands
    global holdingCost
    global backloggingCost
    
    Z = 0
    
    for t in range(1, T):
        K1 = 0
        K2 = 0
        C = 0
        for j in range (1, M):
            K1 = K1 + transportationCostSW(j,t,demands)
        for i in range (1, N):
            K2 = K2 + transportationCostWR(i,t,demands)
        for j in range(1, M):
            for i in range(1, N):
                C = holdingCost * calculateOnHandInventory(i, j, t, demands) + backloggingCost * calculateBacklogging(i, j, t, demands)
        Z += K1 + K2 + C 
    Z+= (penalty1 + penalty2)
    return Z


def roulette_wheel_selection():
    
    population_S = []

    fi = []
    s = 2
    ftotal = 0
    psi = []
    
    pop = population
    funcFitness = fitness_values
    zipped_list = list(zip(pop, funcFitness))
    sorted_zipped_list = sorted(zipped_list, key=lambda x: x[1], reverse=True)
    

    #compute fitness values
    
    for i in range(POP_SIZE):
        pi = i + 1
        
        fi.append(2-s + 2*(s-1)*(pi-1)/(POP_SIZE-1))
        
        ftotal += fi[i]
        
    #compute psi 
    psiTotal = 0  
    for j in fi:
        psi.append(j/ftotal)
        
        #psiTotal += j/ftotal
    #print(psiTotal)
    
    intervals = []
    start = 0.0
    for prob in psi[:-1]:
        end = start + prob
        intervals.append((start, end))
        start = end
    
    # Last interval to ensure sum is exactly 1.0 and end at 1.0
    intervals.append((start, 1.0))
    #print(intervals)
        
    #pick individuals
    for i in range(len(population)):
        r = random.uniform(0.0, 1.0)
        index = 0
        for interval in intervals:
            if r>=interval[0] and r<interval[1]:
                index = intervals.index(interval)
        population_S.append(sorted_zipped_list[index][0])
    #print(len(population_S))
    #print(population_S)
    return population_S


def tournament_selection():
    
    population_S = []

    for _ in range(len(population)): 
        
        person1 = random.choice(range(len(population)))
        person2 = random.choice(range(len(population)))

        if fitness_values[person1] > fitness_values[person2]:
            population_S.append(population[person2])
        else:
            population_S.append(population[person1]) 

    return population_S


def selection():
    if (sys.argv[1] == "rws"):
        return roulette_wheel_selection()
    elif (sys.argv[1] == "ts"):
        return tournament_selection()
    
def selection2(selection):
    if (selection == "rws"):
        return roulette_wheel_selection()
    elif (selection == "ts"):
        return tournament_selection()


def crossover(population_S):
    
    global c
    
    crossover = []
    population_C = []
    i = 0
    
    while (i<len(population_S)):
        if random.random() < c:
            population_C.append(population_S[i])
        else:
            crossover.append(population_S[i])
        i += 1
    
    if (len(crossover)%2 == 1):     #if the parent list is odd, add a random individual to make it even
        crossover.append(random.choice(population_S))
     
    for j in range(len(crossover)//2):
        # Randomly select a crossover point
        crossover_point = random.randint(1, len(crossover[0]) - 1)
        
        # Perform single-point crossover to create two offspring
        offspring1 = crossover[2*j][:crossover_point] + crossover[2*j+1][crossover_point:]
        offspring2 = crossover[2*j+1][:crossover_point] + crossover[2*j][crossover_point:]
        
        population_C.append(offspring1)
        population_C.append(offspring2)
        
    return population_C
        

def mutation(population_C):
    global m
    population_M = []
    # Apply mutation by swapping two randomly selected bits with a certain probability
    for individual in population_C:
        for bit_index_1 in range(6,len(individual)):
            if random.random() < m:
                bit_index_2 = random.randint(6, len(individual) - 1)
                while (bit_index_1 == bit_index_2):
                    bit_index_2 = random.randint(6, len(individual) - 1)
                individual[bit_index_1], individual[bit_index_2] = individual[bit_index_2], individual[bit_index_1]
        population_M.append(individual)
    return population_M

def is_integer(s):     
    try:         
        int(s)         
        return True 
    except ValueError:         
        return False
    
def loadPopulationFromFile(filename):
    pop1 = []
    try:
        with open(filename, 'r') as file:
            for line in file:
                stripped_line = line.strip().replace('[', '').replace(']', '').split(", ")
                stripped_line = [int(x) for x in stripped_line]
                pop1.append(stripped_line)
    except FileNotFoundError:
        print(f"File '{filename}' not found.")
    return pop1


def genetic_algorithm(selection,pop,gen,seed,dem,hold,backlog):
    global population
    global individual
    global fitness_values
    global demands
    global parents
    global holdingCost
    global backloggingCost
    global file1, file2
    global penalty1
    global penalty2
    global POP_SIZE
    global GENERATIONS
    
    last_hit = 0
    bestIndividual = None
    bestFitness = None
    
    
    POP_SIZE = pop
    GENERATIONS = gen
        
        
    
    population = seed
    demands = dem
    holdingCost = hold
    backloggingCost = backlog
    
        

    
    fitness_values = []
    for i in range(POP_SIZE):
        individual = population[i]
        fitness_values.append(calculateFitness())
    
    
    for g in range(GENERATIONS):
        print("\nWe are at generation:", g)
        #print("Population size: ", len(population))
       
        population_S = selection2(selection)
        #print(population_S)
        
        population_C = crossover(population_S)
        #print(population_C)
        
        population_M = mutation(population_C)
        #print(population_M)
        
        fitness_values_M = []
        for i in range(len(population_M)):
            individual = population_M[i]
            fitness_values_M.append(calculateFitness())
        #print(fitness_values)
    
        # Updated population for the next generation
        zipped_list = list(zip(population, fitness_values))
        zipped_list_M = list(zip(population_M, fitness_values_M))
        
        zipped_list = zipped_list + zipped_list_M
        sorted_zipped_list = sorted(zipped_list, key=lambda x: x[1])
        zipped_list = sorted_zipped_list[:POP_SIZE]
        # Empty lists and place the new values
        population = []
        fitness_values = []
        for i in zipped_list:
            population.append(i[0])
            fitness_values.append(float(i[1]))
            
        if bestFitness is None or fitness_values[0] < bestFitness:
            bestIndividual = population[0]
            bestFitness = fitness_values[0]
            last_hit = g

        #print("BEST INDIVIDUAL = " + str(population[0]) + "\nWITH FITNESS " +  str(fitness_values[0]))      #for each generation
    
    print("-------------------------")    
    print("BEST INDIVIDUAL = ", bestIndividual) 
    print("BEST FITNESS = ", bestFitness)
    print("LAST HIT = ", last_hit)
            
    return(bestIndividual, bestFitness, last_hit)