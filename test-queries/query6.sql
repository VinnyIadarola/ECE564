SELECT COUNT(DISTINCT I.SellerID)
FROM 
    Item I,
    Bid B
WHERE I.SellerID = B.UserID
