DROP TABLE IF EXISTS Bid;
DROP TABLE IF EXISTS ItemCategory;
DROP TABLE IF EXISTS Auction;
DROP TABLE IF EXISTS Item;
DROP TABLE IF EXISTS User;


DROP TABLE IF EXISTS Bids;
DROP TABLE IF EXISTS ItemCategorys;
DROP TABLE IF EXISTS Auctions;
DROP TABLE IF EXISTS Items;
DROP TABLE IF EXISTS Users;

-- Users
CREATE TABLE User (
    UserID   VARCHAR(255) PRIMARY KEY,
    Rating   INT NOT NULL,
    Location VARCHAR(255) NULL,
    Country  VARCHAR(255) NULL
);

-- Items    
CREATE TABLE Item (
    ItemID      INT PRIMARY KEY,
    Buy_Price   DECIMAL(10,2) NULL,
    Name        VARCHAR(255) NOT NULL,
    Description TEXT
);



-- Auction
CREATE TABLE Auction (
    ItemID          INT PRIMARY KEY,
    SellerID        VARCHAR(255) NOT NULL,
    First_Bid       DECIMAL(10,2) NOT NULL,
    Currently       DECIMAL(10,2) NOT NULL,
    Number_of_Bids  INT NOT NULL DEFAULT 0, -- could be derived; keep for convenience
    Started         DATETIME NOT NULL,
    Ends            DATETIME NOT NULL,
    FOREIGN KEY (ItemID)  REFERENCES Item(ItemID),
    FOREIGN KEY (SellerID) REFERENCES Users(UserID)
);

-- Bids (many per item)
CREATE TABLE Bid (
    ItemID  INT NOT NULL,
    UserID  VARCHAR(255) NOT NULL,
    Amount  DECIMAL(10,2) NOT NULL,
    Time    DATETIME NOT NULL,
    FOREIGN KEY (ItemID) REFERENCES Item(ItemID),
    FOREIGN KEY (UserID) REFERENCES Users(UserID),
    PRIMARY KEY (ItemID, UserID, Time)
);

-- Item <-> Category (multi-valued Category array)
CREATE TABLE ItemCategory (
    ItemID   INT NOT NULL,
    Category VARCHAR(255) NOT NULL,
    FOREIGN KEY (ItemID) REFERENCES Item(ItemID)
    PRIMARY KEY (ItemID, Category)
);
