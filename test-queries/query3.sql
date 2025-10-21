SELECT COUNT(*)
FROM (
    SELECT DISTINCT ItemID
    FROM 
        ItemCategory
    GROUP BY ItemID
    HAVING COUNT(Category) = 4
)