# Yummy – Restaurant Delivery Database

## Project Overview

Yummy is a restaurant delivery database system developed as part of the Databases course at the Technion in 2025-2026.

The project focuses on designing and implementing a relational database for a restaurant delivery service. It provides database operations for managing customers, orders, dishes, ratings, and order contents, alongside queries for analyzing customer activity, dish performance, and business data.

The implementation combines Python with PostgreSQL and uses SQL queries to perform data manipulation and more advanced database operations.

## Database Design and Implementation

The database consists of six main tables:

- **Customers** – Stores customer information.
- **Orders** – Stores order details, including date, delivery fee, and delivery address.
- **Dishes** – Stores dish information, including name, price, and availability.
- **Placed** – Represents the relationship between customers and the orders they place.
- **Contains** – Represents the dishes included in each order, including their quantities and the prices recorded at the time of the order.
- **Ratings** – Stores customer ratings for dishes.

The implementation includes primary keys, foreign keys, constraints, and cascading deletion rules to maintain data integrity.

### Views

Several database views were created to support more complex queries and aggregate calculations:

- **TotalPriceView** – Calculates the total price of each order, including its delivery fee.
- **CustAvgPriceView** – Calculates the average order price for each customer.
- **DishAvgRatingsView** – Calculates the average rating for each dish, using a default rating when no ratings are available.
- **DishAvgProfitView** – Calculates average dish-related quantities and profit values, grouped by dish and recorded price.
- **OrderProfitView** – Calculates order profit information and extracts the month and year of each order.

### Indexes

Indexes were added to selected columns to support efficient query execution, including customer-order relationships, order contents, dish ratings, and order dates.

## Python Implementation

The project implements a Python data-access layer that communicates with PostgreSQL using `psycopg2`.

The implementation is organized around the database entities and provides the following functionality:

### Database Management
- Creating, clearing, and dropping the database tables, views, and indexes.
- Maintaining database constraints and relationships.

### CRUD Operations
- Adding, retrieving, and deleting customers and orders.
- Adding and retrieving dishes, updating dish prices, and changing dish availability.
- Managing customer-order relationships.
- Adding and removing dishes from orders.
- Managing customer ratings for dishes.

### Basic Queries
- Retrieving the total price of an order.
- Finding customers with the highest average spending.
- Finding the most ordered dish within a given period.
- Checking whether a customer ordered highly rated dishes.

### Advanced Queries
- Identifying customers who left a bad rating on one of lowest rated dishes, but did not order them.
- Identifying active dishes for which the current price results in a lower average profit per order compared to a previous lower price.
- Calculating cumulative profit by month for a given year.
- Generating potential dish recommendations based on relationships between customers and their ratings.

The advanced queries use SQL features such as joins, nested queries, aggregation, and recursive common table expressions (CTEs). The tuples are ordered in a descending or ascending order according to the requirements of the assignment.

## Technologies and Tools

- **Python**
- **PostgreSQL**
- **SQL**
- **psycopg2** – Python PostgreSQL adapter
- **PyCharm** – Development environment
- **pgAdmin 4** – Database management and query testing

## Testing

The implementation was tested throughout development using manual checks and automated tests written by the team.

In addition, the project successfully passed the automated test suite provided by the course staff.

## Team and Contributions

Developed collaboratively with **Sondos Taha**.

We worked together on the database implementation, including its design, Python interface, SQL queries, testing, and debugging.

## Publication and Project Scope

This repository contains the parts of the project developed by the team. Course-provided files and supporting materials that were not developed by us are intentionally excluded.

The project is presented as an academic database implementation, demonstrating practical experience with relational database design, SQL, Python–database integration, and complex queries.

## Skills Demonstrated

- Relational database design and normalization concepts
- SQL queries, joins, aggregation, and subqueries
- Database constraints, views, and indexes
- Python integration with PostgreSQL
- Recursive CTEs and advanced query logic
- Data integrity and database testing
- Collaborative software development
