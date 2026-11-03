dayData = {}
longTermData = {}

def appendToData(input):
    if input is not None:
        try:
            name = input[:3]
            movingIndex = input[4:].index(' ') + 4
            tickVal = float(input[4:movingIndex])
            endIndex = input[movingIndex +1:].index(' ') + movingIndex+1
            tickPrice = float(input[movingIndex+1:endIndex])
            tickTime = float(input[endIndex+1:])
        except:
            return "ERROR"
    # message = f"{stock} {valueOfStock} {stocks['AAA'][0]} {time.time()} {end}"
    # add data to day format {stock: [tick, tick, tick]}
    # check if its a day end - if so move day to long term data
    if dayData.get(name) is not None:
        dayData[name].append([tickVal, tickPrice, tickTime])
    else:
        dayData[name] = [[tickVal, tickPrice, tickTime]]
    if "ENDDAY" in input:
        if longTermData.get(name) is None:
            longTermData[name] = []
        longTermData[name].append(dayData[name])
        dayData[name] = []
    print(f"{name} {tickVal} {tickPrice} {tickTime}")

def getAllDayData():
    return dayData

def getDayData(stock):
    if (dayData[stock]):
        return dayData[stock]
    return {stock: "No data found"}

def getAllLongData():
    return longTermData

def getLongData(stock):
    if (longTermData[stock]):
        return longTermData[stock]
    return {stock: "No data found"}

def setServer(Server):
    global server 
    server = Server