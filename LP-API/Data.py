dayData = {}
longTermData = {}

def appendToData(input):
    if input is not None:
        try:
            # improper parsing going name miss miss all
            name = input[:3]
            movingIndex = input[3:].index(' ') + 3
            tickVal = input[4:movingIndex]
            endIndex = input[movingIndex:].index(' ') + movingIndex
            tickPrice = input[movingIndex:endIndex]
            tickTime = input[endIndex:]
        except:
            return "ERROR"
    # message = f"AAA {valueOfStock} {stocks['AAA'][0]} {time.time()} {end}"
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

def getDayData():
    return dayData

def getDayData(stock):
    if (dayData[stock]):
        return dayData[stock]
    return {stock: "No data found"}

def getLongData():
    return longTermData

def getLongData(stock):
    if (longTermData[stock]):
        return longTermData[stock]
    return {stock: "No data found"}