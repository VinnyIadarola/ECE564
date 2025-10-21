SELECT ItemID
FROM Auction
WHERE Currently = (
    SELECT MAX(Currently)
    FROM Auction
)