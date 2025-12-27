
import random

class GeneticAlgorithm:

    # distance matrix
    d = [
        [0, 4, 6, 7.5, 9, 20, 10, 16, 8],
        [4, 0, 6.5, 4, 10, 5, 7.5, 11, 10],
        [6, 6.5, 0, 7.5, 10, 10, 7.5, 7.5, 7.5],
        [7.5, 4, 7.5, 0, 10, 5, 9, 9, 15],
        [9, 10, 10, 10, 0, 10, 7.5, 7.5, 10],
        [20, 5, 10, 5, 10, 0, 7, 9, 7.5],
        [10, 7.5, 7.5, 9, 7.5, 7, 0, 7, 10],
        [16, 11, 7.5, 9, 7.5, 9, 7, 0, 10],
        [8, 10, 7.5, 15, 10, 7.5, 10, 10, 0]
    ]

    # demand of customers
    q = [0, 1, 2, 1, 2, 1, 4, 2, 2]

    # GA parameters
    JCL = 0.9
    BYL = 0.09
    JYHW = 5
    PSCS = 20

    def __init__(self, rows, times, mans, cars, tons, distance, PW):
        self.rows = rows
        self.times = times
        self.mans = mans
        self.cars = cars
        self.tons = tons
        self.distance = distance
        self.PW = PW

    def run(self):

        print "Start iteration"

        lines = [[0 for _ in range(self.mans)] for _ in range(self.rows)]
        fit = [0 for _ in range(self.rows)]

        # initial population
        for i in range(self.rows):
            j = 0
            while j < self.mans:
                num = int(random.uniform(0, self.mans)) + 1
                if not self.isHas(lines[i], num):
                    lines[i][j] = num
                    j += 1
            fit[i] = self.calFitness(lines[i], False)

        t = 0

        while t < self.times:

            newLines = [[0 for _ in range(self.mans)] for _ in range(self.rows)]
            nextFit = [0 for _ in range(self.rows)]
            randomFit = [0 for _ in range(self.rows)]
            totalFit = 0
            tmpFit = 0

            for i in range(self.rows):
                totalFit += fit[i]

            for i in range(self.rows):
                randomFit[i] = tmpFit + fit[i] / totalFit
                tmpFit += randomFit[i]

            # elitism
            m = fit[0]
            ml = 0
            for i in range(self.rows):
                if m < fit[i]:
                    m = fit[i]
                    ml = i

            for i in range(self.mans):
                newLines[0][i] = lines[ml][i]
            nextFit[0] = fit[ml]

            # hill climbing local search
            self.clMountain(newLines[0])

            nl = 1
            while nl < self.rows:

                r = int(self.randomSelect(randomFit))

                # crossover
                if random.random() < self.JCL and nl + 1 < self.rows:

                    fline = [0 for _ in range(self.mans)]
                    nline = [0 for _ in range(self.mans)]

                    rn = int(self.randomSelect(randomFit))

                    f = int(random.uniform(0, self.mans))
                    l = int(random.uniform(0, self.mans))

                    if f < l:
                        min_i = f
                        max_i = l
                    else:
                        min_i = l
                        max_i = f

                    fpo = 0
                    npo = 0

                    while min_i < max_i:
                        fline[fpo] = lines[rn][min_i]
                        nline[npo] = lines[r][min_i]
                        min_i += 1
                        fpo += 1
                        npo += 1

                    for i in range(self.mans):
                        if not self.isHas(fline, lines[r][i]):
                            fline[fpo] = lines[r][i]
                            fpo += 1

                        if not self.isHas(nline, lines[rn][i]):
                            nline[npo] = lines[rn][i]
                            npo += 1

                    self.change(fline)
                    self.change(nline)

                    for i in range(self.mans):
                        newLines[nl][i] = fline[i]
                        newLines[nl + 1][i] = nline[i]

                    nextFit[nl] = self.calFitness(fline, False)
                    nextFit[nl + 1] = self.calFitness(nline, False)

                    nl += 2

                else:
                    line = [0 for _ in range(self.mans)]
                    for i in range(self.mans):
                        line[i] = lines[r][i]

                    self.change(line)

                    for i in range(self.mans):
                        newLines[nl][i] = line[i]

                    nextFit[nl] = self.calFitness(line, False)
                    nl += 1

            for i in range(self.rows):
                for h in range(self.mans):
                    lines[i][h] = newLines[i][h]
                fit[i] = nextFit[i]

            t += 1

        m = fit[0]
        ml = 0

        for i in range(self.rows):
            if m < fit[i]:
                m = fit[i]
                ml = i

        print "Finished"
        self.calFitness(lines[ml], True)

        print "Best fitness: %f" % m
        print "Best route order:"
        for i in range(self.mans):
            print "%d," % lines[ml][i],
        print ""

    def isHas(self, line, num):
        for i in range(self.mans):
            if line[i] == num:
                return True
        return False

    def calFitness(self, line, isShow):

        carTon = 0
        carDis = 0
        newTon = 0
        newDis = 0
        totalDis = 0

        r = 0
        fore = 0
        M = 0

        for i in range(self.mans):

            newDis = carDis + self.d[fore][line[i]]
            newTon = carTon + self.q[line[i]]

            if newDis + self.d[line[i]][0] > self.distance or newTon > self.tons:
                totalDis += carDis + self.d[fore][0]
                r += 1
                fore = 0
                i -= 1
                carTon = 0
                carDis = 0
            else:
                carDis = newDis
                carTon = newTon
                fore = line[i]

        totalDis += carDis + self.d[fore][0]

        if isShow:
            print "Total distance: %.1f km" % totalDis

        if r - self.cars + 1 > 0:
            M = r - self.cars + 1

        result = 1 / (totalDis + M * self.PW)

        return result

    def clMountain(self, line):
        oldFit = self.calFitness(line, False)

        i = 0
        while i < self.PSCS:
            f = random.uniform(0, self.mans)
            n = random.uniform(0, self.mans)

            self.doChange(line, f, n)

            newFit = self.calFitness(line, False)

            if newFit < oldFit:
                self.doChange(line, f, n)

            i += 1

    def change(self, line):
        if random.random() < self.BYL:
            i = 0
            while i < self.JYHW:
                f = random.uniform(0, self.mans)
                n = random.uniform(0, self.mans)
                self.doChange(line, f, n)
                i += 1

    def doChange(self, line, f, n):
        tmp = line[int(f)]
        line[int(f)] = line[int(n)]
        line[int(n)] = tmp

    def randomSelect(self, ranFit):
        ran = random.random()
        for i in range(self.rows):
            if ran < ranFit[i]:
                return i


ga = GeneticAlgorithm(rows=20, times=25, mans=8, cars=2, tons=8, distance=50, PW=100)

for i in range(20):
    print "Run %d :" % (i + 1)
    ga.run()
