SELECT COUNT(DISTINCT A.SellerID)
FROM 
    Auction A,
    User U
WHERE A.SellerID = U.UserID
    AND U.Rating > 1000 