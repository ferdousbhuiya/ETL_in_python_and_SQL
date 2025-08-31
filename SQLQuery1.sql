create database Linkedin_Empl;
use Linkedin_Empl;

SELECT name, type_desc FROM sys.server_principals WHERE type IN ('S', 'U');
select * from customers;

select state, city, count(customerID) as customerCount from customers
group by state, city
order by customerCount desc;
select * from employees;
select * from orders;
select * from products;