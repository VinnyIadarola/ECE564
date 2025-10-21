SELECT COUNT(DISTINCT A.SellerID)
FROM 
    Auction A,
    Bid B
WHERE A.SellerID = B.UserID
