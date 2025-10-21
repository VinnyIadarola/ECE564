"""
FILE: skeleton_parser.py
------------------
Author: Firas Abuzaid (fabuzaid@stanford.edu)
Author: Perth Charernwattanagul (puch@stanford.edu)
Modified: 10/20/2025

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

# Track users we’ve already written
_seen_users = set()

def transform_value(key, value):
    string_keys = ["Name", "Location", "Country", "Description", "UserID"]
    date_keys = ["Started", "Ends", "Time"]
    money_keys = ["Buy_Price", "First_Bid", "Amount", "Currently"]

    if value is None:
        return "NULL"
    if isinstance(value, list):
        return [transform_value(key, v) for v in value]
    if key in string_keys:
        return '"' + str(value).replace('"', '""') + '"'
    if key in money_keys:
        return transformDollar(value)
    if key in date_keys:
        return '"' + transformDttm(value).replace('"', '""') + '"'
    return str(value)

"""
Parses a single json file. Currently, there's a loop that iterates over each
item in the data set. Your job is to extend this functionality to create all
of the necessary SQL tables for your database.
"""
def parseJson(json_file):
    fileNames = [
        "User",
        "ItemCategory",
        "Item",
        "Bid",
        "Auction"
    ]
    
    try:
        files = {name : open(name+".dat", 'a+', encoding='utf-8') for name in fileNames}
    except:
        print("Error thrown when opening files")
        sys.exit(1)

    # makeTableHeaders(files)
    
    with open(json_file, 'r', encoding='utf-8') as f:
        items = loads(f.read())['Items']
        for item in items:
            data = normalizeFormat(item)

            # Category Table
            categoryTableAppend(data["ItemID"], data["Category"], files["ItemCategory"])

            # User Table
            userTableAppend(data["Bids"], data["Seller"], data["Location"], data["Country"], files["User"])

            # Item Table
            itemTableAppend(data["ItemID"], data["Buy_Price"], data["Name"], data["Description"], files["Item"])

            # Bid Table
            bidTableAppend(data["Bids"], data["ItemID"], files["Bid"])

            # Auction Table
            AuctionTableAppend(
                data["ItemID"],
                data["Seller"]["UserID"] if data["Seller"] else "NULL",
                data["First_Bid"], data["Currently"], data["Number_of_Bids"],
                data["Started"], data["Ends"],
                files["Auction"]
            )

    for h in files.values():
        h.close()

    # then:
    dedupeDatFiles(["User","ItemCategory","Item","Bid","Auction"])


def makeTableHeaders(files):
    def write_if_empty(f, header_line):
        f.flush()
        cur = f.tell()
        f.seek(0)
        is_empty = (f.read(1) == '')
        f.seek(cur)
        if is_empty:
            f.write(header_line + "\n")
            f.flush()

    write_if_empty(files["ItemCategory"], columnSeparator.join(["ItemID", "Category"]))
    write_if_empty(files["User"],        columnSeparator.join(["UserID", "Rating", "Location", "Country"]))
    write_if_empty(files["Item"],        columnSeparator.join(["ItemID", "Buy_Price", "Name", "Description"]))
    write_if_empty(files["Bid"],         columnSeparator.join(["ItemID", "UserID", "Amount", "Time"]))
    write_if_empty(files["Auction"],     columnSeparator.join(["ItemID", "SellerID", "First_Bid", "Currently", "Number_of_Bids", "Started", "Ends"]))


def normalizeFormat(item):
    item_keys = [
        "ItemID", "Name", "Category", "Currently", "Buy_Price", "First_Bid",
        "Number_of_Bids", "Bids", "Location", "Country", "Started", "Ends",
        "Seller", "Description"
    ]
    clean_item = {key: transform_value(key, item.get(key)) for key in item_keys}

    seller = item.get("Seller")
    if seller is None:
        clean_item["Seller"] = None
    else:
        clean_item["Seller"] = {
            "UserID": transform_value("UserID", seller.get("UserID")),
            "Rating": transform_value("Rating", seller.get("Rating"))
        }

    bids = item.get("Bids")
    if not bids:
        clean_item["Bids"] = []
    else:
        clean_bids = []
        for bid in bids:
            true_bid = (bid or {}).get("Bid") or {}
            bidder = (true_bid or {}).get("Bidder") or {}
            clean_bids.append({
                "Bidder": {
                    "UserID": transform_value("UserID", bidder.get("UserID")),
                    "Rating": transform_value("Rating", bidder.get("Rating")),
                    "Location": transform_value("Location", bidder.get("Location")),
                    "Country": transform_value("Country", bidder.get("Country")),
                },
                "Time": transform_value("Time", (true_bid or {}).get("Time")),
                "Amount": transform_value("Amount", (true_bid or {}).get("Amount")),
            })
        clean_item["Bids"] = clean_bids

    return clean_item

"""
Appends to the category table
"""
def categoryTableAppend(itemID, categories, f):
    if not categories or categories == "NULL":
        return
    for category in categories:
        s = itemID + columnSeparator + category + '\n'
        f.write(s)

"""
Adds the seller and bidders to the user table
"""
def userTableAppend(bids, seller, location, country, f):
    if seller is not None:
        user2Add(seller["UserID"], seller["Rating"], location, country, f)
    if not bids:
        return
    for bid in bids:
        if bid is None:
            continue
        bidder = bid["Bidder"]
        if bidder is None:
            continue
        user2Add(bidder["UserID"], bidder["Rating"], bidder["Location"], bidder["Country"], f)

"""
Creates the string for a user and ensures it is not aleady in the table
"""      
def user2Add(userID, rating, location, country, f):
    global _seen_users
    key = userID.strip('"')
    if key in _seen_users:
        return
    _seen_users.add(key)
    s = columnSeparator.join([userID, rating, location, country]) + '\n'
    f.write(s)

def itemTableAppend(itemID, buy_price, name, description, f):
    s = columnSeparator.join([itemID, buy_price, name, description]) + '\n'
    f.write(s)

def bidTableAppend(bids, itemID, f):
    if not bids:
        return
    for bid in bids:
        if bid is None:
            continue
        s = columnSeparator.join([
            itemID,
            bid["Bidder"]["UserID"],
            bid["Amount"],
            bid["Time"]
        ]) + '\n'
        f.write(s)

def AuctionTableAppend(itemID, sellerID, first_bid, currently, number_of_bids, started, ends, f):
    s = columnSeparator.join([
        itemID,
        sellerID,
        first_bid,
        currently,
        number_of_bids,
        started,
        ends
    ]) + '\n'
    f.write(s)

def dedupeDatFiles(file_names):
    def norm(s):
        # normalize only line endings / trailing whitespace; keep internal spaces
        return s.rstrip("\r\n \t")

    for name in file_names:
        path = (name + ".dat")
        try:
            with open(path, 'r', encoding='utf-8') as r:
                lines = r.readlines()
            if not lines:
                continue

            # First non-empty line is treated as header (handles accidental leading blanks)
            i = 0
            while i < len(lines) and norm(lines[i]) == "":
                i += 1
            if i == len(lines):
                continue
            header = lines[i]
            header_key = norm(header)

            seen = set()
            out = []
            # keep any leading blank lines before header
            out.extend(lines[:i])
            out.append(header)
            # mark header as seen so any repeat is dropped
            seen.add(header_key)

            for j in range(i+1, len(lines)):
                key = norm(lines[j])
                if key == "" or key == header_key:
                    # skip empty lines and repeated header
                    continue
                if key in seen:
                    continue
                seen.add(key)
                out.append(lines[j])

            if out != lines:
                with open(path, 'w', encoding='utf-8') as w:
                    w.writelines(out)

        except Exception as e:
            print(f"dedupe failed for {path}: {e}")
            pass


"""
Loops through each json files provided on the command line and passes each file
to the parser
"""
def main(argv):
    if len(argv) < 2:
        print('Usage: python skeleton_json_parser.py <path to json files>', file=sys.stderr)
        sys.exit(1)
    for f in argv[1:]:
        if isJson(f):
            parseJson(f)
            print("Success parsing " + f)

if __name__ == '__main__':
    main(sys.argv)
