from typing import List, Tuple
from psycopg2 import sql
from datetime import datetime
import Utility.DBConnector as Connector
from Utility.ReturnValue import ReturnValue
from Utility.Exceptions import DatabaseException
from Business.Customer import Customer, BadCustomer
from Business.Order import Order, BadOrder
from Business.Dish import Dish, BadDish
from Business.OrderDish import OrderDish


# ---------------------------------- CRUD API: ----------------------------------
# Basic database functions


def create_tables() -> None:
    conn = None
    try:
        conn = Connector.DBConnector()
        conn.execute("CREATE TABLE "
                     "Customers("
                     " cust_id INTEGER PRIMARY KEY CHECK (cust_id > 0),"
                     " full_name TEXT NOT NULL,"
                     " age INTEGER NOT NULL CHECK (age BETWEEN 18 AND 120),"
                     " phone TEXT NOT NULL CHECK (LENGTH(phone) = 10) )")
        conn.execute("CREATE TABLE "
                     "Orders("
                     " order_id INTEGER PRIMARY KEY CHECK (order_id > 0),"
                     " date TIMESTAMP(0) NOT NULL,"
                     " delivery_fee DECIMAL(7,2) NOT NULL CHECK (delivery_fee >= 0),"
                     " delivery_address TEXT NOT NULL CHECK (LENGTH(delivery_address) >= 5) )")
        conn.execute("CREATE TABLE "
                     "Dishes("
                     " dish_id INTEGER PRIMARY KEY CHECK (dish_id > 0),"
                     " name TEXT NOT NULL CHECK (LENGTH(name) >= 4),"
                     " price DECIMAL(7,2) NOT NULL CHECK (price > 0),"
                     " is_active BOOLEAN NOT NULL )")

        # MIGHT NEED TO OMIT FK FOR CUSTOMERS
        # (LATER ON WHEN CUSTOMERS ARE DELETED THEIR ORDERS REMAIN IN THE DATABASE)

        conn.execute("CREATE TABLE "
                     "Placed("
                     " cust_id INTEGER,"
                     " order_id INTEGER PRIMARY KEY,"
                     " FOREIGN KEY (cust_id) REFERENCES Customers(cust_id),"
                     " FOREIGN KEY (order_id) REFERENCES Orders(order_id) ON DELETE CASCADE)")
        conn.execute("CREATE TABLE "
                     "Contains("
                     " order_id INTEGER,"
                     " dish_id INTEGER,"
                     " amount INTEGER NOT NULL CHECK (amount >= 0),"
                     " price DECIMAL(7,2) NOT NULL CHECK (price > 0),"
                     " PRIMARY KEY(order_id, dish_id), "
                     " FOREIGN KEY (order_id) REFERENCES Orders(order_id) ON DELETE CASCADE, "
                     " FOREIGN KEY (dish_id) REFERENCES Dishes(dish_id) )")
        conn.execute("CREATE TABLE "
                     "Ratings("
                     " cust_id INTEGER,"
                     " dish_id INTEGER,"
                     " rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),"
                     " PRIMARY KEY(cust_id, dish_id),"
                     " FOREIGN KEY(cust_id) REFERENCES Customers(cust_id) ON DELETE CASCADE,"
                     " FOREIGN KEY (dish_id) REFERENCES Dishes(dish_id) )" )

        # VIEWS:

        conn.execute("CREATE VIEW TotalPriceView AS"
                     " SELECT O.order_id, COALESCE( SUM( C.amount * C.price ), 0 ) + O.delivery_fee AS total_price"
                     " FROM Orders O LEFT JOIN Contains C"
                     " ON O.order_id = C.order_id "
                     " GROUP BY O.order_id")
        conn.execute("CREATE VIEW CustAvgPriceView AS"
                     " SELECT P.cust_id, AVG(T.total_price) AS avg_price"
                     " FROM Placed P JOIN TotalPriceView T"
                     " ON P.order_id = T.order_id"
                     " GROUP BY P.cust_id" )
        conn.execute("CREATE VIEW DishAvgRatingsView AS"
                     " SELECT d.dish_id, COALESCE(AVG(r.rating), 3) AS avg_rating"
                     " FROM Dishes d LEFT JOIN Ratings r"
                     " ON d.dish_id = r.dish_id"
                     " GROUP BY d.dish_id")
        conn.execute("CREATE VIEW DishAvgProfitView AS"
                     " SELECT dish_id, price,"
                     "        AVG(amount) AS avg_amount,"
                     "        AVG(amount) * price AS avg_profit"
                     " FROM Contains"
                     " GROUP BY dish_id, price")
        conn.execute("CREATE VIEW OrderProfitView AS"
                     " SELECT O.order_id, "
                     "        EXTRACT(MONTH FROM O.date) AS month,"
                     "        EXTRACT(YEAR FROM O.date) AS year,"
                     "        O.delivery_fee + COALESCE(SUM(C.amount * C.price), 0) AS total_profit"
                     " FROM Orders O LEFT JOIN Contains C"
                     " ON O.order_id = C.order_id"
                     " GROUP BY O.order_id")

        # INDEXES

        conn.execute("CREATE INDEX placed_cust_idx ON Placed(cust_id)")
        conn.execute("CREATE INDEX contains_order_idx ON Contains(order_id)")
        conn.execute("CREATE INDEX contains_dish_idx ON Contains(dish_id)")
        conn.execute("CREATE INDEX ratings_dish_idx ON Ratings(dish_id)")
        conn.execute("CREATE INDEX order_date_idx ON Orders (date)")

    except DatabaseException.ConnectionInvalid as e:
        print(e)
    except DatabaseException.NOT_NULL_VIOLATION as e:
        print(e)
    except DatabaseException.CHECK_VIOLATION as e:
        print(e)
    except DatabaseException.UNIQUE_VIOLATION as e:
        print(e)
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        print(e)
    except Exception as e:
        print(e)
    finally:
        conn.close()


def clear_tables() -> None:
    conn = None
    try:
        conn = Connector.DBConnector()
        conn.execute("DELETE FROM Ratings")
        conn.execute("DELETE FROM Contains")
        conn.execute("DELETE FROM Placed")

        conn.execute("DELETE FROM Orders")
        conn.execute("DELETE FROM Dishes")
        conn.execute("DELETE FROM Customers")

    except DatabaseException.ConnectionInvalid as e:
        print(e)
    except DatabaseException.NOT_NULL_VIOLATION as e:
        print(e)
    except DatabaseException.CHECK_VIOLATION as e:
        print(e)
    except DatabaseException.UNIQUE_VIOLATION as e:
        print(e)
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        print(e)
    except Exception as e:
        print(e)
    finally:
        conn.close()


def drop_tables() -> None:
    conn = None
    try:
        conn = Connector.DBConnector()
        conn.execute("DROP VIEW IF EXISTS OrderProfitView")
        conn.execute("DROP VIEW IF EXISTS DishAvgProfitView")
        conn.execute("DROP VIEW IF EXISTS DishAvgRatingsView")
        conn.execute("DROP VIEW IF EXISTS CustAvgPriceView")
        conn.execute("DROP VIEW IF EXISTS TotalPriceView")

        conn.execute("DROP TABLE IF EXISTS Ratings CASCADE")
        conn.execute("DROP TABLE IF EXISTS Contains CASCADE")
        conn.execute("DROP TABLE IF EXISTS Placed CASCADE")

        conn.execute("DROP TABLE IF EXISTS Dishes CASCADE")
        conn.execute("DROP TABLE IF EXISTS Customers CASCADE")
        conn.execute("DROP TABLE IF EXISTS Orders CASCADE")


    except DatabaseException.ConnectionInvalid as e:
        print(e)
    except DatabaseException.NOT_NULL_VIOLATION as e:
        print(e)
    except DatabaseException.CHECK_VIOLATION as e:
        print(e)
    except DatabaseException.UNIQUE_VIOLATION as e:
        print(e)
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        print(e)
    except Exception as e:
        print(e)
    finally:
        conn.close()


# CRUD API


#----------------------------------------------------------------------------------------------------------
#-------------------------------------------------CUSTOMER-------------------------------------------------
def add_customer(customer: Customer) -> ReturnValue:
    conn = None

    try:
        conn = Connector.DBConnector()

        #add the customer, if already there is a customer with the same id an exception is thrown
        query = (sql.SQL("INSERT INTO "
                         "Customers(cust_id, full_name, age, phone) "
                         "VALUES({id}, {fullname}, {age_}, {phone_})")
                 .format(
                    id=sql.Literal(customer.get_cust_id()),
                    fullname=sql.Literal(customer.get_full_name()),
                    age_=sql.Literal(customer.get_age()),
                    phone_=sql.Literal(customer.get_phone()) ) )

        rows_effected, _ = conn.execute(query)
        return ReturnValue.OK

    except DatabaseException.ConnectionInvalid as e:
        return ReturnValue.ERROR
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return ReturnValue.BAD_PARAMS
    except DatabaseException.CHECK_VIOLATION as e:
        return ReturnValue.BAD_PARAMS
    except DatabaseException.UNIQUE_VIOLATION as e:
        return ReturnValue.ALREADY_EXISTS
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return ReturnValue.ERROR
    except Exception as e:
        return ReturnValue.ERROR
    finally:
        conn.close()


def get_customer(customer_id: int) -> Customer:
    conn = None

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("SELECT cust_id, full_name, age, phone "
                         "FROM Customers "
                         "WHERE cust_id = {wanted_id}")
                         .format(wanted_id=sql.Literal(customer_id) ) )

        rows_effected, result = conn.execute(query)

        if result.isEmpty():
            return BadCustomer()

        row = result[0]
        return Customer(row['cust_id'], row['full_name'], row['age'], row['phone'])

    except DatabaseException.ConnectionInvalid as e:
        return BadCustomer()
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return BadCustomer()
    except DatabaseException.CHECK_VIOLATION as e:
        return BadCustomer()
    except DatabaseException.UNIQUE_VIOLATION as e:
        return BadCustomer()
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return BadCustomer()
    except Exception as e:
        return BadCustomer()
    finally:
        conn.close()


def delete_customer(customer_id: int) -> ReturnValue:
    conn = None

    if customer_id is None or customer_id <= 0:
        return ReturnValue.NOT_EXISTS

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("DELETE FROM Customers "
                         "WHERE cust_id = {wanted_id}")
                 .format(wanted_id=sql.Literal(customer_id)))

        rows_effected, result = conn.execute(query)

        if rows_effected == 0:
            return ReturnValue.NOT_EXISTS

        return ReturnValue.OK

    except DatabaseException.ConnectionInvalid as e:
        return ReturnValue.ERROR
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.CHECK_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.UNIQUE_VIOLATION as e:
        return ReturnValue.ERROR
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return ReturnValue.ERROR
    except Exception as e:
        return ReturnValue.ERROR
    finally:
        conn.close()


#-------------------------------------------------CUSTOMER-------------------------------------------------
#----------------------------------------------------------------------------------------------------------


#----------------------------------------------------------------------------------------------------------
#---------------------------------------------------ORDER--------------------------------------------------
def add_order(order: Order) -> ReturnValue:
    conn = None

    try:
        conn = Connector.DBConnector()

        # add the customer, if already there is a customer with the same id an exception is thrown
        query = (sql.SQL("INSERT INTO "
                         "Orders(order_id, date, delivery_fee, delivery_address) "
                         "VALUES({oid}, {dt}, {fee}, {addr})"
                        ).format(oid=sql.Literal(order.get_order_id()),
                                 dt=sql.Literal(order.get_datetime()),
                                 fee=sql.Literal(order.get_delivery_fee()),
                                 addr=sql.Literal(order.get_delivery_address()) ) )

        rows_effected, _ = conn.execute(query)
        return ReturnValue.OK

    except DatabaseException.ConnectionInvalid as e:
        return ReturnValue.ERROR
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return ReturnValue.BAD_PARAMS
    except DatabaseException.CHECK_VIOLATION as e:
        return ReturnValue.BAD_PARAMS
    except DatabaseException.UNIQUE_VIOLATION as e:
        return ReturnValue.ALREADY_EXISTS
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return ReturnValue.ERROR
    except Exception as e:
        return ReturnValue.ERROR
    finally:
        conn.close()


def get_order(order_id: int) -> Order:
    conn = None

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("SELECT order_id, date, delivery_fee, delivery_address"
                         " FROM Orders"
                         " WHERE order_id = {oid}"
                         ).format(oid=sql.Literal(order_id) ) )

        rows_effected, result = conn.execute(query)

        if result.isEmpty():
            return BadOrder()

        row = result[0]
        return Order(row["order_id"], row["date"], float(row["delivery_fee"]), row["delivery_address"])

    except DatabaseException.ConnectionInvalid as e:
        return BadOrder()
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return BadOrder()
    except DatabaseException.CHECK_VIOLATION as e:
        return BadOrder()
    except DatabaseException.UNIQUE_VIOLATION as e:
        return BadOrder()
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return BadOrder()
    except Exception as e:
        return BadOrder()
    finally:
        conn.close()


def delete_order(order_id: int) -> ReturnValue:
    conn = None

    if order_id is None or order_id <= 0:
        return ReturnValue.NOT_EXISTS

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("DELETE FROM Orders "
                         "WHERE order_id = {oid}")
                         .format(oid=sql.Literal(order_id) ) )

        rows_effected, result = conn.execute(query)

        if rows_effected == 0:
            return ReturnValue.NOT_EXISTS

        return ReturnValue.OK

    except DatabaseException.ConnectionInvalid as e:
        return ReturnValue.ERROR
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.CHECK_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.UNIQUE_VIOLATION as e:
        return ReturnValue.ERROR
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return ReturnValue.ERROR
    except Exception as e:
        return ReturnValue.ERROR
    finally:
        conn.close()

#---------------------------------------------------ORDER--------------------------------------------------
#----------------------------------------------------------------------------------------------------------


#----------------------------------------------------------------------------------------------------------
#---------------------------------------------------DISH---------------------------------------------------

def add_dish(dish: Dish) -> ReturnValue:
    conn = None

    try:
        conn = Connector.DBConnector()

        # add the customer, if already there is a customer with the same id an exception is thrown
        query = (sql.SQL("INSERT INTO "
                         "Dishes(dish_id, name, price, is_active) "
                         "VALUES({id}, {name_}, {price_}, {is_active_})")
        .format(
            id=sql.Literal(dish.get_dish_id()),
            name_=sql.Literal(dish.get_name()),
            price_=sql.Literal(dish.get_price()),
            is_active_=sql.Literal(dish.get_is_active()) ) )

        rows_effected, result = conn.execute(query)
        return ReturnValue.OK

    except DatabaseException.ConnectionInvalid as e:
        return ReturnValue.ERROR
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return ReturnValue.BAD_PARAMS
    except DatabaseException.CHECK_VIOLATION as e:
        return ReturnValue.BAD_PARAMS
    except DatabaseException.UNIQUE_VIOLATION as e:
        return ReturnValue.ALREADY_EXISTS
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return ReturnValue.ERROR
    except Exception as e:
        return ReturnValue.ERROR
    finally:
        conn.close()


def get_dish(dish_id: int) -> Dish:
    conn = None

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("SELECT dish_id, name, price, is_active "
                         "FROM Dishes "
                         "WHERE dish_id = {wanted_id}")
                .format(wanted_id=sql.Literal(dish_id) ) )

        rows_effected, result = conn.execute(query)

        if result.isEmpty():
            return BadDish()

        row = result[0]
        return Dish(row['dish_id'], row['name'], float(row['price']), row['is_active'])

    except DatabaseException.ConnectionInvalid as e:
        return BadDish()
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return BadDish()
    except DatabaseException.CHECK_VIOLATION as e:
        return BadDish()
    except DatabaseException.UNIQUE_VIOLATION as e:
        return BadDish()
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return BadDish()
    except Exception as e:
        return BadDish()
    finally:
        conn.close()


def update_dish_price(dish_id: int, price: float) -> ReturnValue:
    conn = None

    if dish_id is None or dish_id <= 0:
        return ReturnValue.NOT_EXISTS
    if price is None or price <= 0:
        return ReturnValue.BAD_PARAMS

    try:
        conn = Connector.DBConnector()

        # add the customer, if already there is a customer with the same id an exception is thrown
        query = (sql.SQL("UPDATE Dishes "
                         "SET price = {price_} "
                         "WHERE dish_id = {wanted_id} AND is_active = TRUE")
        .format(
            wanted_id=sql.Literal(dish_id),
            price_=sql.Literal(price) ) )

        rows_effected, result = conn.execute(query)

        if rows_effected == 0 :
            return ReturnValue.NOT_EXISTS

        return ReturnValue.OK

    except DatabaseException.ConnectionInvalid as e:
        return ReturnValue.ERROR
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.CHECK_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.UNIQUE_VIOLATION as e:
        return ReturnValue.ERROR
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return ReturnValue.ERROR
    except Exception as e:
        return ReturnValue.ERROR
    finally:
        conn.close()


def update_dish_active_status(dish_id: int, is_active: bool) -> ReturnValue:
    conn = None

    if dish_id is None or dish_id <= 0:
        return ReturnValue.NOT_EXISTS

    try:
        conn = Connector.DBConnector()

        # add the customer, if already there is a customer with the same id an exception is thrown
        query = (sql.SQL("UPDATE Dishes "
                         "SET is_active = {is_active_} "
                         "WHERE dish_id = {wanted_id}")
        .format(
            is_active_=sql.Literal(is_active),
            wanted_id=sql.Literal(dish_id) ) )

        rows_effected, result = conn.execute(query)

        if rows_effected == 0:
            return ReturnValue.NOT_EXISTS

        return ReturnValue.OK

    except DatabaseException.ConnectionInvalid as e:
        return ReturnValue.ERROR
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.CHECK_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.UNIQUE_VIOLATION as e:
        return ReturnValue.ERROR
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return ReturnValue.ERROR
    except Exception as e:
        return ReturnValue.ERROR
    finally:
        conn.close()

#---------------------------------------------------DISH---------------------------------------------------
#----------------------------------------------------------------------------------------------------------


#----------------------------------------------------------------------------------------------------------
#--------------------------------------------------PLACED--------------------------------------------------


def customer_placed_order(customer_id: int, order_id: int) -> ReturnValue:
    conn = None

    if customer_id is None or order_id is None or customer_id <= 0 or order_id <= 0:
        return ReturnValue.NOT_EXISTS

    try:
        conn = Connector.DBConnector()

        # add the customer, if already there is a customer with the same id an exception is thrown
        query = (sql.SQL("INSERT INTO Placed(order_id, cust_id)"
                         " VALUES({oid}, {cid})"
                         ).format(oid=sql.Literal(order_id), cid=sql.Literal(customer_id) ) )

        rows_effected, result = conn.execute(query)
        return ReturnValue.OK

    except DatabaseException.ConnectionInvalid as e:
        return ReturnValue.ERROR
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.CHECK_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.UNIQUE_VIOLATION as e:
        return ReturnValue.ALREADY_EXISTS
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except Exception as e:
        return ReturnValue.ERROR
    finally:
        conn.close()


def get_customer_that_placed_order(order_id: int) -> Customer:
    conn = None

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("SELECT c.cust_id, c.full_name, c.age, c.phone "
                         "FROM Placed oc JOIN Customers c "
                         "ON oc.cust_id = c.cust_id "
                         "WHERE oc.order_id = {oid}"
                ).format(oid=sql.Literal(order_id)))

        rows_effected, result = conn.execute(query)

        if result.isEmpty():
            return BadCustomer()

        row = result[0]
        return Customer(row["cust_id"], row["full_name"], row["age"], row["phone"])

    except DatabaseException.ConnectionInvalid as e:
        return BadCustomer()
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return BadCustomer()
    except DatabaseException.CHECK_VIOLATION as e:
        return BadCustomer()
    except DatabaseException.UNIQUE_VIOLATION as e:
        return BadCustomer()
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return BadCustomer()
    except Exception as e:
        return BadCustomer()
    finally:
        conn.close()

#--------------------------------------------------PLACED--------------------------------------------------
#----------------------------------------------------------------------------------------------------------


#----------------------------------------------------------------------------------------------------------
#-------------------------------------------------CONTAINS-------------------------------------------------

def order_contains_dish(order_id: int, dish_id: int, amount: int) -> ReturnValue:
    conn = None

    if amount is None or amount < 0:
        return ReturnValue.BAD_PARAMS
    if order_id is None or dish_id is None or order_id <= 0 or dish_id <= 0:
        return ReturnValue.NOT_EXISTS

    try:
        conn = Connector.DBConnector()

        # add the customer, if already there is a customer with the same id an exception is thrown
        query = (sql.SQL("INSERT INTO Contains(order_id, dish_id, amount, price) "
                         "SELECT {oid}, d.dish_id, {amt}, d.price "
                         "FROM Dishes d "
                         "WHERE d.dish_id = {did} AND d.is_active = TRUE"
                ).format(oid=sql.Literal(order_id),
                         did=sql.Literal(dish_id),
                         amt=sql.Literal(amount) ) )

        rows_effected, result = conn.execute(query)
        if rows_effected is None or rows_effected <= 0:
            return ReturnValue.NOT_EXISTS
        return ReturnValue.OK

    except DatabaseException.ConnectionInvalid as e:
        return ReturnValue.ERROR
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.CHECK_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.UNIQUE_VIOLATION as e:
        return ReturnValue.ALREADY_EXISTS
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except Exception as e:
        return ReturnValue.ERROR
    finally:
        conn.close()


def order_does_not_contain_dish(order_id: int, dish_id: int) -> ReturnValue:
    conn = None

    if order_id is None or dish_id is None or order_id <= 0 or dish_id <= 0:
        return ReturnValue.NOT_EXISTS

    try:
        conn = Connector.DBConnector()

        # add the customer, if already there is a customer with the same id an exception is thrown
        query = (sql.SQL("DELETE FROM Contains "
                         "WHERE order_id = {oid} AND dish_id = {did}"
                ).format(oid=sql.Literal(order_id),
                         did=sql.Literal(dish_id) ) )

        rows_effected, result = conn.execute(query)

        if rows_effected == 0:
            return ReturnValue.NOT_EXISTS

        return ReturnValue.OK

    except DatabaseException.ConnectionInvalid as e:
        return ReturnValue.ERROR
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.CHECK_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.UNIQUE_VIOLATION as e:
        return ReturnValue.ERROR
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return ReturnValue.ERROR
    except Exception as e:
        return ReturnValue.ERROR
    finally:
        conn.close()


def get_all_order_items(order_id: int) -> List[OrderDish]:
    conn = None
    result_list: List[OrderDish] = []

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("SELECT dish_id, amount, price "
                         "FROM Contains "
                         "WHERE order_id = {oid} "
                         "ORDER BY dish_id ASC"
                ).format(oid=sql.Literal(order_id) ) )

        rows_effected, result = conn.execute(query)

        for row in result:
            result_list.append(OrderDish(row["dish_id"], row["amount"], float(row["price"])))

        return result_list

    except DatabaseException.ConnectionInvalid as e:
        return result_list
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return result_list
    except DatabaseException.CHECK_VIOLATION as e:
        return result_list
    except DatabaseException.UNIQUE_VIOLATION as e:
        return result_list
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return result_list
    except Exception as e:
        return result_list
    finally:
        conn.close()

#-------------------------------------------------CONTAINS-------------------------------------------------
#----------------------------------------------------------------------------------------------------------


#----------------------------------------------------------------------------------------------------------
#--------------------------------------------------RATINGS-------------------------------------------------

def customer_rated_dish(cust_id: int, dish_id: int, rating: int) -> ReturnValue:
    conn = None

    if cust_id is None or dish_id is None or cust_id <= 0 or dish_id <= 0:
        return ReturnValue.NOT_EXISTS
    if rating is None or rating < 1 or rating > 5:
        return ReturnValue.BAD_PARAMS

    try:
        conn = Connector.DBConnector()

        # add the customer, if already there is a customer with the same id an exception is thrown
        query = (sql.SQL("INSERT INTO "
                         "Ratings(cust_id, dish_id, rating) "
                         "VALUES({cust_id_}, {dish_id_}, {rating_})")
        .format(
            cust_id_=sql.Literal(cust_id),
            dish_id_=sql.Literal(dish_id),
            rating_=sql.Literal(rating) ) )

        rows_effected, result = conn.execute(query)
        return ReturnValue.OK

    except DatabaseException.ConnectionInvalid as e:
        return ReturnValue.ERROR
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.CHECK_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.UNIQUE_VIOLATION as e:
        return ReturnValue.ALREADY_EXISTS
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except Exception as e:
        return ReturnValue.ERROR
    finally:
        conn.close()


def customer_deleted_rating_on_dish(cust_id: int, dish_id: int) -> ReturnValue:
    conn = None

    if cust_id is None or dish_id is None or cust_id <= 0 or dish_id <= 0:
        return ReturnValue.NOT_EXISTS

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("DELETE FROM Ratings "
                         "WHERE cust_id = {cust_id_} AND dish_id = {dish_id_}")
                 .format(cust_id_=sql.Literal(cust_id),
                         dish_id_=sql.Literal(dish_id) ) )

        rows_effected, result = conn.execute(query)

        if rows_effected == 0:
            return ReturnValue.NOT_EXISTS

        return ReturnValue.OK

    except DatabaseException.ConnectionInvalid as e:
        return ReturnValue.ERROR
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.CHECK_VIOLATION as e:
        return ReturnValue.NOT_EXISTS
    except DatabaseException.UNIQUE_VIOLATION as e:
        return ReturnValue.ERROR
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return ReturnValue.ERROR
    except Exception as e:
        return ReturnValue.ERROR
    finally:
        conn.close()

def get_all_customer_ratings(cust_id: int) -> List[Tuple[int, int]]:
    conn = None

    if cust_id is None or cust_id <= 0:
        return []

    result_list: List[Tuple[int, int]] = []

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("SELECT dish_id, rating "
                         "FROM Ratings "
                         "WHERE cust_id = {cust_id_} "
                         "ORDER BY dish_id ASC")
                 .format(cust_id_=sql.Literal(cust_id) ) )

        rows_effected, result = conn.execute(query)

        for row in result:
            result_list.append((row['dish_id'], row['rating']))

        return result_list

    except DatabaseException.ConnectionInvalid as e:
        return result_list
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return result_list
    except DatabaseException.CHECK_VIOLATION as e:
        return result_list
    except DatabaseException.UNIQUE_VIOLATION as e:
        return result_list
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return result_list
    except Exception as e:
        return result_list
    finally:
        conn.close()

#--------------------------------------------------RATINGS-------------------------------------------------
#----------------------------------------------------------------------------------------------------------


# ---------------------------------- BASIC API: ----------------------------------

# Basic API


def get_order_total_price(order_id: int) -> float:
    conn = None

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("SELECT total_price"
                         " FROM TotalPriceView"
                         " WHERE order_id = {oid}")
                .format(oid=sql.Literal(order_id) ) )

        rows_effected, result = conn.execute(query)

        if result.isEmpty():
            return 0.0

        return float(result[0]["total_price"])

    except DatabaseException.ConnectionInvalid as e:
        return 0.0
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return 0.0
    except DatabaseException.CHECK_VIOLATION as e:
        return 0.0
    except DatabaseException.UNIQUE_VIOLATION as e:
        return 0.0
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return 0.0
    except Exception as e:
        return 0.0
    finally:
        conn.close()


def get_customers_spent_max_avg_amount_money() -> List[int]:
    conn = None
    result_list: List[int] = []

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("SELECT cust_id"
                         " FROM CustAvgPriceView AS CA"
                         " WHERE CA.avg_price = ("
                         "          SELECT MAX(C.avg_price)"
                         "          FROM CustAvgPriceView AS C"
                         "      )"
                         " ORDER BY CA.cust_id ASC")
                 .format())

        rows_effected, result = conn.execute(query)

        for row in result:
            result_list.append((row['cust_id']))

        return result_list

    except DatabaseException.ConnectionInvalid as e:
        return result_list
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return result_list
    except DatabaseException.CHECK_VIOLATION as e:
        return result_list
    except DatabaseException.UNIQUE_VIOLATION as e:
        return result_list
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return result_list
    except Exception as e:
        return result_list
    finally:
        conn.close()


def get_most_ordered_dish_in_period(start: datetime, end: datetime) -> Dish:
    conn = None

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("SELECT d.dish_id, d.name, d.price, d.is_active "
                         "FROM Dishes d "
                         "JOIN ( "
                         "   SELECT od.dish_id, SUM(od.amount) AS total_amount "
                         "   FROM Contains od "
                         "   JOIN Orders o ON od.order_id = o.order_id "
                         "   WHERE o.date BETWEEN {start} AND {end} "
                         "   GROUP BY od.dish_id "
                         ") agg ON d.dish_id = agg.dish_id "
                         "ORDER BY agg.total_amount DESC, d.dish_id ASC "
                         "LIMIT 1")
                 .format(start=sql.Literal(start),
                         end=sql.Literal(end) ) )

        rows_effected, result = conn.execute(query)

        if result.isEmpty():
            return BadDish()

        row = result[0]
        return Dish(row['dish_id'], row['name'], float(row['price']), row['is_active'])

    except DatabaseException.ConnectionInvalid as e:
        return BadDish()
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return BadDish()
    except DatabaseException.CHECK_VIOLATION as e:
        return BadDish()
    except DatabaseException.UNIQUE_VIOLATION as e:
        return BadDish()
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return BadDish()
    except Exception as e:
        return BadDish()
    finally:
        conn.close()

def did_customer_order_top_rated_dishes(cust_id: int) -> bool:
    conn = None

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("SELECT 1"
                         " FROM Placed P JOIN Contains C"
                         " ON P.order_id = C.order_id "
                         " WHERE P.cust_id = {cust_id} AND"
                         " C.dish_id IN "
                         "    ( SELECT dish_id "
                         "    FROM DishAvgRatingsView "
                         "    ORDER BY avg_rating DESC, dish_id ASC "
                         "    LIMIT 5)"
                         " LIMIT 1")
                 .format(cust_id=sql.Literal(cust_id)))

        rows_effected, result = conn.execute(query)

        if result.isEmpty():
            return False

        return True

    except DatabaseException.ConnectionInvalid as e:
        return False
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return False
    except DatabaseException.CHECK_VIOLATION as e:
        return False
    except DatabaseException.UNIQUE_VIOLATION as e:
        return False
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return False
    except Exception as e:
        return False
    finally:
        conn.close()


# ---------------------------------- ADVANCED API: ----------------------------------

# Advanced API


def get_customers_rated_but_not_ordered() -> List[int]:
    conn = None
    result_list: List[int] = []

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("SELECT DISTINCT cust_id"
                         " FROM Ratings r JOIN ("
                         "      SELECT dish_id "
                         "      FROM DishAvgRatingsView "
                         "      ORDER BY avg_rating ASC, dish_id ASC"
                         "      LIMIT 5 ) AS lowest "
                         " ON lowest.dish_id = r.dish_id "
                         " WHERE r.rating < 3 AND NOT EXISTS "
                         "      (SELECT 1"
                         "      FROM Placed P JOIN Contains C"
                         "      ON P.order_id = C.order_id "
                         "      WHERE P.cust_id = r.cust_id AND C.dish_id = r.dish_id )"
                         " ORDER BY r.cust_id ASC")
                 .format())

        rows_effected, result = conn.execute(query)

        for row in result:
            result_list.append((row['cust_id']))

        return result_list

    except DatabaseException.ConnectionInvalid as e:
        return result_list
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return result_list
    except DatabaseException.CHECK_VIOLATION as e:
        return result_list
    except DatabaseException.UNIQUE_VIOLATION as e:
        return result_list
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return result_list
    except Exception as e:
        return result_list
    finally:
        conn.close()


def get_non_worth_price_increase() -> List[int]:
    conn = None
    result_list: List[int] = []

    try:
        conn = Connector.DBConnector()
        query = (sql.SQL(
            "SELECT d.dish_id "
            "FROM Dishes d "
            "JOIN DishAvgProfitView cp "
            "  ON cp.dish_id = d.dish_id AND cp.price = d.price "
            "WHERE d.is_active = TRUE "
            "  AND EXISTS ( "
            "        SELECT 1 FROM DishAvgProfitView lp "
            "        WHERE lp.dish_id = d.dish_id AND lp.price < d.price ) "
            "  AND cp.avg_profit < ( "
            "        SELECT MAX(lp.avg_profit) "
            "        FROM DishAvgProfitView lp "
            "        WHERE lp.dish_id = d.dish_id AND lp.price < d.price ) "
            "ORDER BY d.dish_id ASC"
        ))

        _, result = conn.execute(query)

        for row in result:
            result_list.append(row['dish_id'])

        return result_list

    except DatabaseException.ConnectionInvalid as e:
        return result_list
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return result_list
    except DatabaseException.CHECK_VIOLATION as e:
        return result_list
    except DatabaseException.UNIQUE_VIOLATION as e:
        return result_list
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return result_list
    except Exception as e:
        return result_list
    finally:
        conn.close()


def get_cumulative_profit_per_month(year: int) -> List[Tuple[int, float]]:
    conn = None
    result_list: List[Tuple[int, float]] = []

    try:
        conn = Connector.DBConnector()

        query = (sql.SQL("SELECT M.month AS month, COALESCE(SUM(OP.total_profit), 0) AS profit"
                         " FROM ("
                         "      SELECT 1 AS month UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION"
                         "      SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION"
                         "      SELECT 9 UNION SELECT 10 UNION SELECT 11 UNION SELECT 12"
                         "      ) AS M"
                         " LEFT JOIN OrderProfitView AS OP"
                         " ON OP.year = {year_} AND OP.month <= M.month"
                         " GROUP BY M.month"
                         " ORDER BY M.month DESC")
                 .format(year_=sql.Literal(year)))

        _, result = conn.execute(query)

        for row in result:
            result_list.append((row["month"], float(row["profit"])))

        return result_list

    except DatabaseException.ConnectionInvalid as e:
        return result_list
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return result_list
    except DatabaseException.CHECK_VIOLATION as e:
        return result_list
    except DatabaseException.UNIQUE_VIOLATION as e:
        return result_list
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return result_list
    except Exception as e:
        return result_list
    finally:
        conn.close()


def get_potential_dish_recommendations(cust_id: int) -> List[int]:
    conn = None

    if cust_id is None or cust_id <= 0:
        return []

    result_list: List[int] = []

    try:
        conn = Connector.DBConnector()

        query = sql.SQL("""
            WITH RECURSIVE SimilarCustomers(cust_id) AS (
                SELECT {cid}
                UNION
                SELECT DISTINCT r2.cust_id
                FROM SimilarCustomers sc
                    JOIN Ratings r1 ON sc.cust_id = r1.cust_id
                    JOIN Ratings r2 ON r1.dish_id = r2.dish_id
                WHERE r1.rating >= 4 AND r2.rating >= 4 AND r2.cust_id <> sc.cust_id
            )
            SELECT DISTINCT r.dish_id
            FROM Ratings r JOIN SimilarCustomers sc
            ON r.cust_id = sc.cust_id
            WHERE r.rating >= 4
              AND r.dish_id NOT IN (
                    SELECT c.dish_id
                    FROM Placed p JOIN Contains c 
                    ON p.order_id = c.order_id
                    WHERE p.cust_id = {cid}
              )
            ORDER BY r.dish_id ASC
        """).format(cid=sql.Literal(cust_id))

        _, result = conn.execute(query)

        for row in result:
            result_list.append((row['dish_id']))

        return result_list


    except DatabaseException.ConnectionInvalid as e:
        return result_list
    except DatabaseException.NOT_NULL_VIOLATION as e:
        return result_list
    except DatabaseException.CHECK_VIOLATION as e:
        return result_list
    except DatabaseException.UNIQUE_VIOLATION as e:
        return result_list
    except DatabaseException.FOREIGN_KEY_VIOLATION as e:
        return result_list
    except Exception as e:
        return result_list
    finally:
        conn.close()
