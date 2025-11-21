## Table of Contents

1. <a href="#1-users">Users</a>
   1. <a href="#11-employee">Employee</a>
   2. <a href="#12-auditor">Auditor</a>
   3. <a href="#13-payroll">Payroll</a>
2. <a href="#2-trips">Trips</a>
3. <a href="#3-expenses">Expenses</a>

## 1. Users

There are three main users for this application: Employees, Auditors, and Payroll. Each has their own set of responsibilities and permissions in the app. They are outlined below.

### 1.1. Employee

Almost every user in the system is an Employee. Users with this role are able to create Trips and all related data, and they can view, edit, or delete Trips that belong to them. Their main objective while using the app is to get reimbursed for expenses they incur while on their work-related Trip. Employees also have to submit their Trips to Auditors for review. Finally, Employees are able to see the status of their Trips and a summation of reimbursed and in-review expenses.

> As an Employee, I want an easy way to let my job know what I spent on my trip so I can be reimbursed as much as possible.

### 1.2. Auditor

Auditors are the next step in the workflow. Users with this role have the responsibility of approving or denying Trips that are submitted for review by Employees. They must leave a comment on the Trip if they reject it and send it back to the Employee for correction. A user with the Auditor role can _also_ have the Employee role, so be careful that they cannot approve their own Trips!

> As an Auditor, I need to be able to review submitted Trips and decide whether to approve or reject them so the company doesn't reimburse expenses they shouldn't.

### 1.3. Payroll

Payroll employees have one job: view approved Trips for each user, and "print" a check to reimburse that employee for all Trips that are approved. They are also able to see a [ledger](https://en.wikipedia.org/wiki/Ledger) of all reimbursement checks that are printed.

> As a Payroll employee, I have to be able to print checks for Employees so they are reimbursed in full for approved Trips.

## 2. Trips

The core entity in this app is a Trip. A Trip entity represents some work-related travel that an Employee is taking. Trips are owned by one User. Each Trip also has a status, to keep track of where it is during its lifetime. A Trip _cannot_ be submitted while its end date is in the future. After the Trip's end date has passed, the owning User can submit the draft for review. Then, it can be either rejected and sent back to the Employee for action, or approved and added to the Employee's credit.

## 3. Expenses

An Expense represents one purchase made by the User on their Trip. This business has a few categories for Expenses, some of which have unique rules:

1. Meal

   1. A meal cannot be added manually by the user. The user is given one meal for every 8 hours they are on travel, **only if** their trip distance is over 50 miles.

2. Travel - i.e. airplane tickets, Uber rides, etc.
3. Entertainment

   1. Entertainment is only 50% refundable to the employee. For instance, if the Employee took a client to a museum and spent $24 to get in, then they would be refunded $12.

4. Supplies & Incidentals
5. Mileage
   1. Mileage is measured in, well, miles. The company has a per-mile fixed rate that they reimburse employees with.

Expenses also can store image(s) of receipts associated with them. This allows Employees to give physical proof of purchase to the company for when they review Expenses.
