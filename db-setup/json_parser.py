"""
FILE: json_parser.py
------------------
This module parses eBay-style JSON files and extracts structured data for database import.
It normalizes and transforms fields (dates, dollar amounts, strings), and writes out .dat files
for Users, Items, Bids, and Item Categories. It also deduplicates entries in output files.
Main functions include parsing JSON, transforming values, and appending normalized data to files.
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
Transforms the value depending on what type the data is
"""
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
Goes through the JSON items and ensures each item has the all key instantiated then ensures the values are properly formatted by calling 
transform_value
"""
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
            ## All of the or {} ensure .get can be called later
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
Goes through the Seller and all Bidders in Bids and appends them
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
Actually Appends to the User dat file 
"""      
def user2Add(userID, rating, location, country, f):
    s = columnSeparator.join([userID, rating, location, country]) + '\n'
    f.write(s)



"""
Appends the Bid information 
"""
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



"""
Combined Item and Auction table appends into one since it was redundant by idk
"""
def itemTableAppend(itemID, buy_price, name, description, sellerID, first_bid, currently, number_of_bids, started, ends, f):
    s = columnSeparator.join([
        itemID,
        buy_price, 
        name, 
        description,
        sellerID,
        first_bid,
        currently,
        number_of_bids,
        started,
        ends
    ]) + '\n'
    f.write(s)



"""
Goes through all the files and removes any duplicate entries
"""
def dedupeDatFiles(file_names, has_header=False, base_path=""):
    def norm(s): return s.rstrip("\r\n \t")

    for name in file_names:
        path = base_path + name + ".dat"
        try:
            with open(path, 'r', encoding='utf-8') as r:
                lines = r.readlines()
            if not lines:
                continue

            i = 0
            while i < len(lines) and norm(lines[i]) == "":
                i += 1
            if i == len(lines):
                continue

            seen = set()
            out = []
            # keep leading blanks
            out.extend(lines[:i])

            if has_header: # old prob can remove now cus headers are gone
                header = lines[i]
                header_key = norm(header)
                out.append(header)
                seen.add(header_key)
                start = i + 1
            else:
                start = i  # treat first line as data

            for j in range(start, len(lines)):
                key = norm(lines[j])
                if key == "":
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



"""
Parses a single json file. Currently, there's a loop that iterates over each
item in the data set. Your job is to extend this functionality to create all
of the necessary SQL tables for your database.
"""
def parseJson(json_file):
    BASE_PATH = "../dat_files/"
    fileNames = [
        "User",
        "ItemCategory",
        "Item",
        "Bid",
    ]
    
    try:
        files = {name : open(BASE_PATH + name+".dat", 'a+', encoding='utf-8') for name in fileNames}
    except:
        print("Error thrown when opening files")
        sys.exit(1)

    
    with open(json_file, 'r', encoding='utf-8') as f:
        items = loads(f.read())['Items']
        for item in items:
            data = normalizeFormat(item)

            # Category Table
            categoryTableAppend(data["ItemID"], data["Category"], files["ItemCategory"])

            # User Table
            userTableAppend(data["Bids"], data["Seller"], data["Location"], data["Country"], files["User"])


            # Bid Table
            bidTableAppend(data["Bids"], data["ItemID"], files["Bid"])

            # Item Table
            itemTableAppend(
                data["ItemID"],
                data["Buy_Price"], 
                data["Name"], 
                data["Description"],
                data["Seller"]["UserID"] if data["Seller"] else "NULL",
                data["First_Bid"], data["Currently"], data["Number_of_Bids"],
                data["Started"], data["Ends"],
                files["Item"]
            )

    for h in files.values():
        h.close()

    dedupeDatFiles(fileNames, base_path=BASE_PATH)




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
