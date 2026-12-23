-- Independently recompute both percentages from the source table.
SELECT program, year, SUM(n) AS facilities,
       SUM(n * completeness) / SUM(n) AS completeness,
       SUM(n * timeliness) / SUM(n) AS timeliness
FROM clusters
GROUP BY program, year
ORDER BY program, year;
