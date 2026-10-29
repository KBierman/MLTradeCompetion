dayData = {}
longTermData = {}

def appendToData(input):
    # add data to day format {stock: [tick, tick, tick]}
    # check if its a day end - if so move day to long term data
    dayData.append(input)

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