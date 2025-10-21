SELECT COUNT(DISTINCT I.SellerID)
FROM 
    Item I,
    User U
WHERE I.SellerID = U.UserID
    AND U.Rating > 1000 