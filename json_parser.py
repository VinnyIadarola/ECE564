
"""
FILE: skeleton_parser.py
------------------
Author: Firas Abuzaid (fabuzaid@stanford.edu)
Author: Perth Charernwattanagul (puch@stanford.edu)
Modified: 04/21/2014

Skeleton parser for CS564 programming project 1. Has useful imports and
functions for parsing, including:

1) Directory handling -- the parser takes a list of eBay json files
and opens each file inside of a loop. You just need to fill in the rest.
2) Dollar value conversions -- the json files store dollar value amounts in
a string like $3,453.23 -- we provide a function to convert it to a string
like XXXXX.xx.
3) Date/time conversions -- the json files store dates/ times in the form
Mon-DD-YY HH:MM:SS -- we wrote a function (transformDttm) that converts to the
for YYYY-MM-DD HH:MM:SS, which will sort chronologically in SQL.

Your job is to implement the parseJson function, which is invoked on each file by
the main function. We create the initial Python dictionary object of items for
you; the rest is up to you!
Happy parsing!
"""

import sys
from json import loads
from re import sub

columnSeparator = "|"

# Dictionary of months used for date transformation
MONTHS = {'Jan':'01','Feb':'02','Mar':'03','Apr':'04','May':'05','Jun':'06',\
        'Jul':'07','Aug':'08','Sep':'09','Oct':'10','Nov':'11','Dec':'12'}

"""
Returns true if a file ends in .json
"""
def isJson(f):
    return len(f) > 5 and f[-5:] == '.json'

"""
Converts month to a number, e.g. 'Dec' to '12'
"""
def transformMonth(mon):
    if mon in MONTHS:
        return MONTHS[mon]
    else:
        return mon

"""
Transforms a timestamp from Mon-DD-YY HH:MM:SS to YYYY-MM-DD HH:MM:SS
"""
def transformDttm(dttm):
    dttm = dttm.strip().split(' ')
    dt = dttm[0].split('-')
    date = '20' + dt[2] + '-'
    date += transformMonth(dt[0]) + '-' + dt[1]
    return date + ' ' + dttm[1]

"""
Transform a dollar value amount from a string like $3,453.23 to XXXXX.xx
"""

def transformDollar(money):
    if money == None or len(money) == 0:
        return money
    return sub(r'[^\d.]', '', money)




"""
Ensures each string is quotation safe for SQLite imports or set to "NULL"
"""
def strSafe(s):
    if s == None:
        return "NULL"
    else:
        return  '\"' + s.replace('\"','\"\"') + '\"' ## surround all strings with double quotes

"""
Transforms the string to an integer or -1 if null
"""
def str2IntSafe(num):
    return (num) if num != None else "NULL"
  

def money2Safe(money):
    return transformDollar(money) if money != None else "NULL"


def date2Safe(date):
    return transformDttm(date) if date != None else "NULL"



"""
Transforms the current value based on 
    "The current highest bid. This amount is always equal to the
    amount of the highest bid, or First_Bid if there are no bids.",
"""
# def currently2Safe(curr, no_bids, first_bid):
#     if (first_bid == None) and (no_bids != None) or (no_bids != 0):
#         return -1
#     elif (no_bids != None) or (no_bids != 0):
#         return money2Safe(first_bid)
#     elif curr != None:
#         return money2Safe(curr)
#     else: 
#       return -1



"""
Parses a single json file. Currently, there's a loop that iterates over each
item in the data set. Your job is to extend this functionality to create all
of the necessary SQL tables for your database.
"""
def parseJson(json_file):
    # setting up defaults
    BASE_PATH = "./dat_files/"
    fileNames = [
        "User",
        "ItemCategory",
        "Item",
        "Bid",
        "Auction"
    ]
    
    # open all the files we will write to
    try:
        files = {name : open(BASE_PATH+name+".dat", 'w+') for name in fileNames}
    except:
        print("Error thrown when opening files")
        sys.exit(1)


    makeTableHeaders(files)
    
    
        
    with open(json_file, 'r') as f:
        items = loads(f.read())['Items'] # creates a Python dictionary of Items for the supplied json file
        for item in items:
            """
            TODO: traverse the items dictionary to extract information from the
            given `json_file' and generate the necessary .dat files to generate
            the SQL tables based on your relation design
            """


            data = normalizeFormat(item)
                                
                    

            
            ## Category Table 
            categoryTableAppend(data["ItemID"], data["Category"], files["ItemCategory"])

            
            ## User Table
            userTableAppend(data["Bids"], data["Seller"], data["Location"], data["Country"], files["User"])
            
                        
            ## Item Table TODO could throw an error here since not all seem to have buy_price
            itemTableAppend(data["ItemID"], data["Buy_Price"], data["Name"], data["Description"], files["Item"])
 
            
            ## Bid Table
            bidTableAppend(data["Bids"], data["ItemID"], files["Bid"])
          
            ## Auction Table
            AuctionTableAppend(data["ItemID"], data["Seller"]["UserID"], data["First_Bid"], data["Currently"], data["Number_of_Bids"], data["Started"], data["Ends"], files["Auction"])
          
          




def makeTableHeaders(files):
    # Category Table headers
    category_headers = columnSeparator.join(["ItemID", "Category"])
    files["ItemCategory"].write(category_headers + "\n")

    # User Table headers
    user_headers = columnSeparator.join(["Bids", "Seller", "Location", "Country"])
    files["User"].write(user_headers + "\n")

    # Item Table headers
    item_headers = columnSeparator.join(["ItemID", "Buy_Price", "Name", "Description"])
    files["Item"].write(item_headers + "\n")

    # Bid Table headers
    bid_headers = columnSeparator.join(["ItemID", "UserID", "Amount", "Time"])
    files["Bid"].write(bid_headers + "\n")

    # Auction Table headers
    auction_headers = columnSeparator.join(["ItemID", "SellerID", "First_Bid", "Currently", "Number_of_Bids", "Started", "Ends"])
    files["Auction"].write(auction_headers + "\n")



def normalizeFormat(item):
    # Top-level fields
    item_keys = [
        "ItemID", "Name", "Category", "Currently", "Buy_Price", "First_Bid",
        "Number_of_Bids", "Bids", "Location", "Country", "Started", "Ends",
        "Seller", "Description"
    ]
    clean_item = {k: item.get(k) for k in item_keys}

    # Seller
    seller = item.get("Seller")
    if seller is None:
        clean_item["Seller"] = None
    else:
        clean_item["Seller"] = {
            "UserID": seller.get("UserID"),
            "Rating": seller.get("Rating"),
        }

    # Bids
    bids = item.get("Bids")
    if bids is None:
        clean_item["Bids"] = None
    else:
        clean_bids = []
        for bid in bids:
            bidder = (bid or {}).get("Bidder") or {}
            clean_bids.append({
                "Bidder": {
                    "UserID": bidder.get("UserID"),
                    "Rating": bidder.get("Rating"),
                    "Location": bidder.get("Location"),
                    "Country": bidder.get("Country"),
                },
                "Time": (bid or {}).get("Time"),
                "Amount": (bid or {}).get("Amount"),
            })
        clean_item["Bids"] = clean_bids


    return clean_item

                    
            
        

    



"""
Appends to the category table
"""
def categoryTableAppend(itemID, categories, f):
    for c in categories: # Many Categories map to one ItemID
        ## Debug breakpoints if needed
        safe_itemID =  str2IntSafe(itemID)
        safe_category = strSafe(c)
        
        s = safe_itemID + columnSeparator + safe_category + '\n'
        
        f.write(s)


"""
Adds the seller and bidders to the user table
"""
def userTableAppend(bids, seller, location, country, f):
    if seller != None:
        user2Add(seller["UserID"], seller["Rating"], location, country, f)
        
    if bids == None: return
    
    for bid in bids:
        if bid == None: continue ## skip empty bids
        bidder = bid["Bidder"]
        
        if bidder == None: continue ## skip any empty bidders
        user2Add(bidder["UserID"], bidder["Rating"], bidder["Location"], bidder["Country"], f)
        
        
"""
Creates the string for a user and ensures it is not aleady in the table
"""      
def user2Add(userID, rating, location, country, f):
    ## Debug Breakpoint if needed
    safe = [
        str2IntSafe(userID), 
        str2IntSafe(rating), 
        strSafe(location), 
        strSafe(country)
    ]
    s = columnSeparator.join(safe) + '\n'
    
    ## Ensure no duplicate tuples
    for line in f:
        if s in line: #TODO prob can just check for the userID but i think this may be more robust
            return
    
    f.write(s)

        
        
def itemTableAppend(itemID, buy_price, name, description, f):
    ## Debug Breakpoint if needed
    safe = [
        str2IntSafe(itemID),
        money2Safe(buy_price),
        strSafe(name),
        strSafe(description)
    ]
    s = columnSeparator.join(safe) + '\n'
    
    f.write(s)
        
    
def bidTableAppend(bids, itemID, f):
    if bids == None: return
    
    for bid in bids:
        if bid == None: continue ## skip empty bids
     ## Debug Breakpoint if needed
        safe = [
            str2IntSafe(itemID),
            str2IntSafe(bid["Bidder"]["UserID"]),
            money2Safe(bid["Amount"]),
            date2Safe(bid["Time"])
        ]
        s = columnSeparator.join(safe) + '\n'
        
        f.write(s)



    
def AuctionTableAppend(itemID, sellerID, first_bid, currently, number_of_bids, started, ends, f):
    ## Debug Breakpoint if needed
    safe = [
        str2IntSafe(itemID),
        str2IntSafe(sellerID),
        money2Safe(first_bid),
        money2Safe(currently),
        str2IntSafe(number_of_bids),
        date2Safe(started),
        date2Safe(ends)
    ]
    s = columnSeparator.join(safe) + '\n'
    
    f.write(s)

        
        



    
    

"""
Loops through each json files provided on the command line and passes each file
to the parser
"""
def main(argv):
    if len(argv) < 2:
        print >> sys.stderr, 'Usage: python skeleton_json_parser.py <path to json files>'
        sys.exit(1)
    # loops over all .json files in the argument
    for f in argv[1:]:
        if isJson(f):
            parseJson(f)
            print ("Success parsing " + f)

if __name__ == '__main__':
    main(sys.argv)
