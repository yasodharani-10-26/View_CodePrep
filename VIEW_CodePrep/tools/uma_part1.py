"""Part 1: Basics & I/O, number programs, special numbers, patterns (from 'Uma Overall Coding Dump Question Bank')."""
import math, string
from uma_lib import *

B = "Basics & I/O"
# ---------------------------------------------------------------- printf / scanf
Q("Hello, World!", B, "Output with printf", "Easy", "Print the message Hello, World! exactly as shown.", lambda s: "Hello, World!",
  lambda r, b: "", kind="none", outf="Hello, World!", big=False, ntests=2)


def s_types(s):
    a, f, c = s.split(); return f"Integer: {int(a)}\nFloat: {float(f):.2f}\nCharacter: {c}"
Q("Read and Display Different Data Types", B, "Variables, data types and scanf", "Easy",
  "Read an integer, a floating-point number and a character, then display them as shown (the float with exactly two decimal places).",
  s_types, lambda r, b: f"{r.randint(-999, 9999)} {r.randint(0, 99999) / 100} {r.choice('ABCxyz#@7')}",
  inf="One line: an integer, a floating-point number (at most 2 decimals) and a character, separated by spaces.",
  outf="Three lines: Integer: <i>, Float: <f with 2 decimals>, Character: <c>", big=False,
  samples=["25 98.5 A"])

NAMES = ["Ananya Rao", "Bhavya Sri", "K Charitha", "Deepika", "Divya Teja", "Harini", "Keerthi Reddy", "Lahari", "Meghana", "Navya"]
def s_stud(s):
    L = s.split("\n"); return f"Name: {L[0].strip()}\nRoll Number: {L[1].strip()}\nBranch: {L[2].strip()}\nYear: {L[3].strip()}\nCGPA: {float(L[4]):.2f}"
Q("Student Bio-data", B, "Variables, data types and scanf", "Easy",
  "Read the details of a student — name (may contain spaces), roll number, branch, year and CGPA — and display them in the format shown, with the CGPA to two decimal places.",
  s_stud, lambda r, b: f"{r.choice(NAMES)}\n22NM1A05{r.randint(10, 99)}\n{r.choice(['CSE', 'ECE', 'IT', 'CSM', 'EEE'])}\n{r.choice(['I', 'II', 'III', 'IV'])}\n{r.randint(500, 1000) / 100}",
  inf="Five lines: name, roll number, branch, year, CGPA.", outf="Five lines exactly as in the sample.", big=False,
  samples=["Ananya Rao\n22NM1A0501\nCSE\nIV\n8.7"], hints=["Read the name with fgets / getline / nextLine (it can contain spaces)."])

Q("Display Date in DD/MM/YYYY", B, "Variables, data types and scanf", "Easy",
  "Read the day, month and year separately and display the date in the format DD/MM/YYYY (day and month with two digits).",
  lambda s: "{:02d}/{:02d}/{:04d}".format(*ints(s)), lambda r, b: f"{r.randint(1, 28)} {r.randint(1, 12)} {r.randint(1990, 2030)}",
  inf="One line: day month year.", outf="The date as DD/MM/YYYY.", big=False, samples=["5 8 2026"], hints=["Use %02d in printf (String.format in Java)."])

# ---------------------------------------------------------------- arithmetic
def s_ops(s):
    a, b = ints(s); q = abs(a) // abs(b) * (1 if a * b >= 0 else -1); rem = a - b * q
    return f"{a + b}\n{a - b}\n{a * b}\n{q}\n{rem}"
Q("Arithmetic Operations", B, "Assignment and arithmetic operators", "Easy",
  "Read two integers a and b and print their sum, difference (a - b), product, quotient (a / b, integer division truncating toward zero, as in C and Java) and remainder (a % b), each on its own line.",
  s_ops, lambda r, b: f"{r.randint(-1000, 1000)} {r.choice([x for x in range(-50, 51) if x])}", inf="One line: a and b (b is not 0).", outf="Five lines.",
  cons="|a| <= 1000, 1 <= |b| <= 50", big=False, samples=["17 5", "-7 2"], hints=["In Python, // floors negative results — use int(a / b) for truncation."])

Q("Area and Circumference of a Circle", B, "Assignment and arithmetic operators", "Easy",
  "Read the radius r of a circle and print its area and circumference, each with exactly two decimal places. Use pi = 3.14159265358979.",
  lambda s: f"{math.pi * int(s) ** 2:.2f}\n{2 * math.pi * int(s):.2f}", g_num(1, 1000), kind="num", outf="Two lines: area, circumference.", cons="1 <= r <= 1000", big=False, samples=["7"])

Q("Rectangle Area and Perimeter", B, "Assignment and arithmetic operators", "Easy",
  "Read the length and breadth of a rectangle and print its area and perimeter on separate lines.",
  lambda s: (lambda l, b: f"{l * b}\n{2 * (l + b)}")(*ints(s)), lambda r, b: f"{r.randint(1, 10**5)} {r.randint(1, 10**5)}",
  inf="One line: length and breadth.", outf="Two lines: area, perimeter.", cons="1 <= length, breadth <= 10^5 (use 64-bit for the area)", big=False, samples=["12 5"])

Q("Area of a Triangle", B, "Assignment and arithmetic operators", "Easy",
  "Read the base and height of a triangle and print its area (0.5 x base x height) with exactly two decimal places.",
  lambda s: (lambda b_, h: f"{b_ * h / 2:.2f}")(*ints(s)), lambda r, b: f"{r.randint(1, 1000)} {r.randint(1, 1000)}",
  inf="One line: base and height (integers).", outf="The area with two decimals.", big=False, samples=["10 7"])

Q("Total and Average Marks", B, "Assignment and arithmetic operators", "Easy",
  "Read the marks of five subjects and print the total and the average (with exactly two decimal places).",
  lambda s: (lambda m: f"{sum(m)}\n{sum(m) / 5:.2f}")(ints(s)), lambda r, b: arr(r, 5, 0, 100),
  inf="One line: five integers (0-100).", outf="Two lines: total, average.", big=False, samples=["78 85 90 66 71"])

Q("Simple Interest and Total Amount", B, "Assignment and arithmetic operators", "Easy",
  "Read the principal P, the yearly rate of interest R (in %) and the time T (in years). Print the simple interest (P x R x T / 100) and the total amount (P + interest), each with two decimal places.",
  lambda s: (lambda p, r_, t: f"{p * r_ * t / 100:.2f}\n{p + p * r_ * t / 100:.2f}")(*ints(s)), lambda r, b: f"{r.randint(1000, 10**6)} {r.randint(1, 15)} {r.randint(1, 10)}",
  inf="One line: P R T (integers).", outf="Two lines: interest, total amount.", big=False, samples=["10000 8 3"])

def s_temp(s):
    v, u = s.split(); v = int(v)
    return f"{v * 9 / 5 + 32:.2f} F" if u == "C" else f"{(v - 32) * 5 / 9:.2f} C"
Q("Temperature Converter", B, "Assignment and arithmetic operators", "Easy",
  "Read a temperature value and its unit (C or F). Convert Celsius to Fahrenheit (F = C x 9/5 + 32) or Fahrenheit to Celsius (C = (F - 32) x 5/9). Print the converted value with two decimals followed by the new unit.",
  s_temp, lambda r, b: f"{r.randint(-50, 150)} {r.choice('CF')}", inf="One line: value (integer) and unit C or F.", outf="e.g. 98.60 F", big=False, samples=["37 C", "212 F"])

Q("Days to Weeks and Days", B, "Assignment and arithmetic operators", "Easy",
  "Read a number of days and convert it into weeks and remaining days.",
  lambda s: f"{int(s) // 7} weeks {int(s) % 7} days", g_num(0, 10**6), kind="num", outf="X weeks Y days", big=False, samples=["45"])

Q("Swap Two Numbers", B, "Assignment and arithmetic operators", "Easy",
  "Read two integers a and b, swap them (try both with and without a third variable) and print the values after swapping.",
  lambda s: (lambda a, b_: f"a = {b_}, b = {a}")(*ints(s)), lambda r, b: f"{r.randint(-10**6, 10**6)} {r.randint(-10**6, 10**6)}",
  inf="One line: a and b.", outf="a = <new a>, b = <new b>", big=False, samples=["10 20"])

def s_bill(s):
    t = ints(s); n = t[0]; tot = sum(t[1 + 2 * i] * t[2 + 2 * i] for i in range(n)); return f"{tot // 100}.{tot % 100:02d}"
Q("Shopping Bill", B, "Assignment and arithmetic operators", "Easy",
  "A customer buys N products. For each product the quantity and the price in paise are given. Print the total bill in rupees with two decimal places (100 paise = 1 rupee).",
  s_bill, lambda r, b: (lambda n: f"{n}\n" + "\n".join(f"{r.randint(1, 20)} {r.randint(100, 99999)}" for _ in range(n)))(r.randint(1, 10)),
  inf="First line: N. Next N lines: quantity and price (in paise).", outf="Total in rupees, two decimals.", big=False, samples=["3\n2 4550\n1 12000\n5 999"],
  hints=["Add everything in paise (integers), then print rupees and paise."])

Q("Monthly and Annual Salary", B, "Assignment and arithmetic operators", "Easy",
  "An employee works H hours in a month at an hourly wage of W rupees. Print the monthly salary and the annual salary (12 months).",
  lambda s: (lambda h, w: f"{h * w}\n{12 * h * w}")(*ints(s)), lambda r, b: f"{r.randint(1, 300)} {r.randint(50, 5000)}",
  inf="One line: H and W.", outf="Two lines.", big=False, samples=["160 250"])

# ---------------------------------------------------------------- selection statements
Q("Even or Odd", B, "Selection statements", "Easy", "Read an integer N and print Even if it is even, otherwise Odd.",
  lambda s: "Even" if int(s) % 2 == 0 else "Odd", g_num(-10**9, 10**9), kind="num", big=False, samples=["24", "-7"])
Q("Positive, Negative or Zero", B, "Selection statements", "Easy", "Read an integer and print Positive, Negative or Zero.",
  lambda s: "Positive" if int(s) > 0 else "Negative" if int(s) < 0 else "Zero", lambda r, b: str(r.choice([0, r.randint(-100, 100)])), kind="num", big=False, samples=["15", "0"])
Q("Largest and Smallest of Three", B, "Selection statements", "Easy", "Read three integers and print the largest and the smallest, separated by a space.",
  lambda s: f"{max(ints(s))} {min(ints(s))}", lambda r, b: arr(r, 3, -100, 100), inf="One line: three integers.", big=False, samples=["12 45 7"])
Q("Vowel or Consonant", B, "Selection statements", "Easy", "Read an English letter (upper or lower case) and print Vowel or Consonant.",
  lambda s: "Vowel" if s.strip().lower() in "aeiou" else "Consonant", g_str(1, 1, string.ascii_letters), kind="str", big=False, samples=["e", "K"])

def s_div35(s):
    n = int(s); return "Divisible by both 3 and 5" if n % 15 == 0 else "Divisible by 3 only" if n % 3 == 0 else "Divisible by 5 only" if n % 5 == 0 else "Divisible by neither"
Q("Divisible by 3 and 5", B, "Selection statements", "Easy", "Read a positive integer N and print one of: Divisible by both 3 and 5, Divisible by 3 only, Divisible by 5 only, Divisible by neither.",
  s_div35, g_num(1, 10**6), kind="num", big=False, samples=["45", "20"])
Q("Scholarship Eligibility", B, "Logical operators (&&, ||)", "Easy",
  "A student gets a scholarship if marks >= 80 AND attendance >= 75. Read the marks and attendance percentage and print Eligible or Not Eligible.",
  lambda s: "Eligible" if ints(s)[0] >= 80 and ints(s)[1] >= 75 else "Not Eligible", lambda r, b: f"{r.randint(50, 100)} {r.randint(50, 100)}", inf="One line: marks and attendance.", big=False, samples=["85 80", "92 60"])
Q("Placement Eligibility", B, "Logical operators (&&, ||)", "Easy",
  "A student is eligible for placement if CGPA >= 7.0 OR the student has a certification (1 = yes, 0 = no). Print Eligible or Not Eligible.",
  lambda s: "Eligible" if float(s.split()[0]) >= 7.0 or s.split()[1] == "1" else "Not Eligible", lambda r, b: f"{r.randint(50, 100) / 10} {r.randint(0, 1)}",
  inf="One line: CGPA and certification flag.", big=False, samples=["6.5 1", "6.8 0"])
Q("Blood Donation Eligibility", B, "Logical operators (&&, ||)", "Easy",
  "A person can donate blood if age is between 18 and 65 (inclusive) and weight >= 50 kg. Read age and weight and print Can Donate or Cannot Donate.",
  lambda s: "Can Donate" if 18 <= ints(s)[0] <= 65 and ints(s)[1] >= 50 else "Cannot Donate", lambda r, b: f"{r.randint(10, 80)} {r.randint(35, 100)}", inf="One line: age and weight.", big=False, samples=["25 62", "17 70"])

def s_cls(s):
    c = s[0]; return "Uppercase Letter" if c.isupper() else "Lowercase Letter" if c.islower() else "Digit" if c.isdigit() else "Special Character"
Q("Classify a Character", B, "Selection statements", "Easy", "Read a single character and print Uppercase Letter, Lowercase Letter, Digit or Special Character.",
  s_cls, g_str(1, 1, string.ascii_letters + string.digits + "#$%&*@!?"), kind="str", big=False, samples=["G", "7", "#"])
Q("Grade from Marks", B, "Selection statements", "Easy", "Read marks (0-100) and print the grade: A for 80-100, B for 60-79, C for 40-59, F below 40.",
  lambda s: "A" if int(s) >= 80 else "B" if int(s) >= 60 else "C" if int(s) >= 40 else "F", g_num(0, 100), kind="num", big=False, samples=["86", "39"])
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
Q("Day of the Week", B, "switch statement", "Easy", "Read a number 1-7 and print the day name (1 = Monday ... 7 = Sunday). For any other number print Invalid.",
  lambda s: DAYS[int(s) - 1] if 1 <= int(s) <= 7 else "Invalid", g_num(0, 9), kind="num", big=False, samples=["3", "9"])
MONTHS = "January February March April May June July August September October November December".split()
Q("Month Name", B, "switch statement", "Easy", "Read a month number 1-12 and print the month name, or Invalid for any other number.",
  lambda s: MONTHS[int(s) - 1] if 1 <= int(s) <= 12 else "Invalid", g_num(0, 14), kind="num", big=False, samples=["8", "13"])

def s_calc(s):
    a, op, b = s.split(); a, b = int(a), int(b)
    if op in "/%" and b == 0: return "Division by zero"
    q = abs(a) // abs(b) * (1 if a * b >= 0 else -1) if b else 0
    return str({"+": a + b, "-": a - b, "*": a * b, "/": q, "%": a - b * q if b else 0}[op])
Q("Simple Calculator", B, "switch statement", "Easy",
  "Read an expression 'a op b' where op is one of + - * / %. Print the result (integer division and remainder truncate toward zero). If op is / or % and b is 0, print Division by zero.",
  s_calc, lambda r, b: f"{r.randint(-100, 100)} {r.choice('+-*/%')} {r.randint(-10, 10)}", inf="One line: a op b.", big=False, samples=["12 * 4", "7 / 0"])

def s_atm(s):
    L = s.split("\n"); bal = int(L[0]); n = int(L[1]); out = []
    for i in range(n):
        p = L[2 + i].split(); c = int(p[0])
        if c == 1: out.append(f"Balance: {bal}")
        elif c == 2: bal += int(p[1]); out.append(f"Deposited: {p[1]}")
        elif c == 3:
            a = int(p[1])
            if a > bal: out.append("Insufficient balance")
            elif a % 100: out.append("Enter amount in multiples of 100")
            else: bal -= a; out.append(f"Withdrawn: {a}")
        else: out.append("Thank you"); break
    return "\n".join(out)
def g_atm(r, b):
    n = r.randint(2, 10); ops = []
    for _ in range(n - 1):
        c = r.randint(1, 3); ops.append(str(c) if c == 1 else f"{c} {r.choice([r.randint(1, 90) * 100, r.randint(1, 9000)])}")
    ops.append("4"); return f"{r.randint(0, 50) * 100}\n{n}\n" + "\n".join(ops)
Q("ATM Menu Simulation", B, "switch statement", "Easy",
  "Simulate an ATM. The starting balance is given, then N menu choices: 1 = Balance Enquiry, 2 X = Deposit X, 3 X = Withdraw X, 4 = Exit. Print one line per choice: 'Balance: B', 'Deposited: X', 'Withdrawn: X', 'Insufficient balance' (X > balance), 'Enter amount in multiples of 100' (X not a multiple of 100), or 'Thank you' for Exit (stop processing after Exit).",
  s_atm, g_atm, inf="First line: balance. Second line: N. Next N lines: a choice (with an amount for 2 and 3).", outf="One line per processed choice.", big=False,
  samples=["5000\n5\n1\n2 1500\n3 2300\n3 9000\n4"], hints=["Use a loop with a switch on the choice; break out of the loop on 4."])

# ---------------------------------------------------------------- loops
Q("Print 1 to N", B, "Loops (for / while / do-while)", "Easy", "Print the numbers from 1 to N separated by spaces. (Practise it with for, while and do-while loops.)",
  lambda s: " ".join(map(str, range(1, int(s) + 1))), g_num(1, 1000), kind="num", big=False, samples=["10"])
Q("Print N to 1", B, "Loops (for / while / do-while)", "Easy", "Print the numbers from N down to 1 separated by spaces.",
  lambda s: " ".join(map(str, range(int(s), 0, -1))), g_num(1, 1000), kind="num", big=False, samples=["5"])
Q("Even and Odd Numbers up to N", B, "Loops (for / while / do-while)", "Easy", "Print all even numbers from 1 to N on the first line and all odd numbers from 1 to N on the second line (print -1 if a line would be empty).",
  lambda s: "\n".join(" ".join(map(str, x)) or "-1" for x in (range(2, int(s) + 1, 2), range(1, int(s) + 1, 2))), g_num(1, 500), kind="num", big=False, samples=["10", "1"])
Q("Multiplication Table", B, "Loops (for / while / do-while)", "Easy", "Print the multiplication table of N from 1 to 10 in the format 'N x i = product'.",
  lambda s: "\n".join(f"{int(s)} x {i} = {int(s) * i}" for i in range(1, 11)), g_num(1, 1000), kind="num", big=False, samples=["7"])
Q("Multiplication Tables 1 to N", B, "Nested loops", "Easy", "Using nested loops, print the multiplication tables from 1 to N. Each table is one line containing the 10 products i x 1 ... i x 10 separated by spaces.",
  lambda s: "\n".join(" ".join(str(i * j) for j in range(1, 11)) for i in range(1, int(s) + 1)), g_num(1, 20), kind="num", big=False, samples=["3"])
Q("Divisible by Both 3 and 5 up to N", B, "Loops (for / while / do-while)", "Easy", "Print all numbers from 1 to N that are divisible by both 3 and 5, separated by spaces, or -1 if there are none.",
  lambda s: " ".join(map(str, range(15, int(s) + 1, 15))) or "-1", g_num(1, 2000), kind="num", big=False, samples=["100"])
Q("Sum of Natural, Even and Odd Numbers", B, "Loops (for / while / do-while)", "Easy", "For a given N print three lines: the sum of 1..N, the sum of even numbers in 1..N, and the sum of odd numbers in 1..N.",
  lambda s: (lambda n: f"{n * (n + 1) // 2}\n{(n // 2) * (n // 2 + 1)}\n{((n + 1) // 2) ** 2}")(int(s)), g_num(1, 10**6), kind="num", cons="1 <= N <= 10^6 (use 64-bit sums)", big=False, samples=["10"])
Q("Factorial of N", B, "Loops (for / while / do-while)", "Easy", "Print N! (the product 1 x 2 x ... x N; 0! = 1). Try it with a loop and with recursion.",
  lambda s: str(math.factorial(int(s))), g_num(0, 20), kind="num", cons="0 <= N <= 20 (use 64-bit integers)", big=False, samples=["5", "0"])
Q("Squares and Cubes up to N", B, "Loops (for / while / do-while)", "Easy", "For every i from 1 to N print a line with i, i^2 and i^3 separated by spaces.",
  lambda s: "\n".join(f"{i} {i * i} {i ** 3}" for i in range(1, int(s) + 1)), g_num(1, 100), kind="num", big=False, samples=["4"])
Q("Multiples of K up to N", B, "Loops (for / while / do-while)", "Easy", "Read N and K and print all multiples of K from 1 to N separated by spaces, or -1 if none.",
  lambda s: (lambda n, k: " ".join(map(str, range(k, n + 1, k))) or "-1")(*ints(s)), lambda r, b: f"{r.randint(1, 500)} {r.randint(1, 60)}", inf="One line: N and K.", big=False, samples=["100 5"])
Q("ASCII Values of A to Z", B, "Loops (for / while / do-while)", "Easy", "Print every uppercase letter from A to Z with its ASCII value, one per line, as 'A 65'.",
  lambda s: "\n".join(f"{c} {ord(c)}" for c in string.ascii_uppercase), lambda r, b: "", kind="none", big=False, ntests=2)

def s_sent(s):
    v = []
    for x in ints(s):
        if x == 0: break
        v.append(x)
    if not v: return "No numbers"
    return f"Count: {len(v)}\nSum: {sum(v)}\nLargest: {max(v)}\nSmallest: {min(v)}\nEven: {sum(1 for x in v if x % 2 == 0)}\nOdd: {sum(1 for x in v if x % 2)}"
Q("Read Numbers Until 0", B, "Loops (while / do-while with sentinel)", "Easy",
  "Keep reading integers until 0 is entered (0 is not part of the data). Print the count, sum, largest, smallest, and how many were even and odd, in the format shown. If the first number is 0, print No numbers.",
  s_sent, lambda r, b: " ".join([str(r.choice([x for x in range(-50, 51) if x])) for _ in range(r.randint(0, 15))] + ["0"]),
  inf="Integers separated by spaces/newlines, ending with 0.", outf="Six lines as in the sample.", big=False, samples=["5 -3 8 12 7 0", "0"])

def s_pow(s):
    a, n = ints(s); return str(a ** n)
Q("Power of a Number", B, "Loops (for / while / do-while)", "Easy", "Read a base a and an exponent n (n >= 0) and print a^n using a loop (or recursion).",
  s_pow, lambda r, b: (lambda a: f"{a} {r.randint(0, int(62 / max(1, math.log2(abs(a) + 1))))}")(r.randint(-9, 12)), inf="One line: a and n.", cons="The answer fits in a signed 64-bit integer.", big=False, samples=["2 10", "-3 3"])

# ---------------------------------------------------------------- number programs
M = "Math"
Q("Count the Digits", M, "Number programs", "Easy", "A banking application must count the digits of a transaction ID. Print the number of digits of a non-negative integer N (0 has 1 digit).",
  lambda s: str(len(s.strip())), lambda r, b: str(r.choice([0, r.randint(1, 10**r.randint(1, 18))])), kind="num", cons="0 <= N <= 10^18", big=False, samples=["45872"])
Q("Product of Digits", M, "Number programs", "Easy", "Print the product of all digits of a positive integer N.",
  lambda s: str(math.prod(map(int, s.strip()))), g_num(1, 10**12), kind="num", big=False, samples=["234"])
Q("Sum of First and Last Digit", M, "Number programs", "Easy", "Print the sum of the first and the last digit of a positive integer N (for a one-digit number, the digit is both first and last).",
  lambda s: str(int(s.strip()[0]) + int(s.strip()[-1])), g_num(1, 10**15), kind="num", big=False, samples=["5837", "7"])
Q("Swap First and Last Digits", M, "Number programs", "Easy", "Swap the first and last digits of a positive integer N and print the new number (leading zeros, if any, are dropped).",
  lambda s: (lambda d: str(int(d if len(d) == 1 else d[-1] + d[1:-1] + d[0])))(s.strip()), g_num(1, 10**15), kind="num", big=False, samples=["12345", "1200"])
Q("Even and Odd Digits Count", M, "Number programs", "Easy", "Count the even digits and the odd digits of a positive integer N and print 'Even = x, Odd = y'.",
  lambda s: f"Even = {sum(1 for c in s.strip() if int(c) % 2 == 0)}, Odd = {sum(1 for c in s.strip() if int(c) % 2)}", g_num(1, 10**17), kind="num", big=False, samples=["123456"])
Q("Sum of Even and Odd Digits", M, "Number programs", "Easy", "Print the sum of the even digits and the sum of the odd digits of a positive integer N as 'Even sum = x, Odd sum = y'.",
  lambda s: f"Even sum = {sum(int(c) for c in s.strip() if int(c) % 2 == 0)}, Odd sum = {sum(int(c) for c in s.strip() if int(c) % 2)}", g_num(1, 10**17), kind="num", big=False, samples=["123456"])
def fib_series(s):
    n = int(s); a, b = 0, 1; out = []
    for _ in range(n): out.append(a); a, b = b, a + b
    return " ".join(map(str, out))
Q("Fibonacci Series", M, "Number programs", "Easy", "Print the first N terms of the Fibonacci series starting 0 1, separated by spaces.",
  fib_series, g_num(1, 90), kind="num", cons="1 <= N <= 90 (use 64-bit integers)", big=False, samples=["7"])

def is_fib(n):
    a, b = 0, 1
    while a < n: a, b = b, a + b
    return a == n
Q("Is It a Fibonacci Number?", M, "Number programs", "Easy", "Print YES if N belongs to the Fibonacci series (0, 1, 1, 2, 3, 5, 8, ...), otherwise NO.",
  lambda s: "YES" if is_fib(int(s)) else "NO", lambda r, b: str(r.choice([r.randint(0, 10**15), [0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987, 1597, 2584, 832040, 2971215073][r.randint(0, 19)]])), kind="num", cons="0 <= N <= 10^15", big=False, samples=["21", "22"])

def nfac(n):
    c = 0; i = 1
    while i * i <= n:
        if n % i == 0: c += 1 if i * i == n else 2
        i += 1
    return c
Q("Count Factors of a Number", M, "Number programs", "Easy", "Print how many positive divisors N has.",
  lambda s: str(nfac(int(s))), g_num(1, 10**12, big=(10**12 - 1000, 10**12)), kind="num", cons="1 <= N <= 10^12 (an O(N) loop is too slow: loop only up to sqrt(N))", samples=["12"], tl=1)

def nth_prime(n):
    lim = max(30, int(n * (math.log(n + 1) + math.log(math.log(n + 3))) + 10)); sv = bytearray([1]) * (lim + 1); sv[0] = sv[1] = 0
    for i in range(2, int(lim ** .5) + 1):
        if sv[i]: sv[i * i::i] = bytearray(len(sv[i * i::i]))
    c = 0
    for i in range(lim + 1):
        if sv[i]:
            c += 1
            if c == n: return str(i)
Q("N-th Prime Number", M, "Number programs", "Medium", "Print the N-th prime number (the 1st prime is 2).",
  lambda s: nth_prime(int(s)), g_num(1, 2000, big=(90000, 100000)), kind="num", cons="1 <= N <= 10^5", samples=["10"], hints=["Use the Sieve of Eratosthenes up to about 1.3 million."])
Q("Perfect Square Check", M, "Number programs", "Easy", "Print YES if N is a perfect square, otherwise NO.",
  lambda s: "YES" if math.isqrt(int(s)) ** 2 == int(s) else "NO", lambda r, b: str(r.choice([r.randint(0, 10**18), r.randint(0, 10**9) ** 2])), kind="num", cons="0 <= N <= 10^18 (avoid floating-point errors)", big=False, samples=["144", "150"])

def s_powmod(s):
    a, n = ints(s); return str(pow(a, n, MOD))
Q("Fast Exponentiation (a^n mod 10^9+7)", M, "Divide and conquer", "Medium", "Compute a^n modulo 1000000007 for very large n.",
  s_powmod, lambda r, b: f"{r.randint(0, 10**9)} {r.randint(0, 10**18)}", inf="One line: a and n.", cons="0 <= a <= 10^9, 0 <= n <= 10^18", big=False, samples=["2 10", "3 1000000000000"],
  hints=["a^n = (a^(n/2))^2 for even n.", "Square the base and halve n each step: O(log n)."])

# ---------------------------------------------------------------- special numbers (single test + range listing)
def special(title, test, desc, sample, lo=1, hi=10**5, rhi=10**5, tl=2):
    def sol(s):
        t = ints(s); n, a, b = t
        lst = [x for x in range(a, b + 1) if test(x)]
        return ("YES" if test(n) else "NO") + "\n" + (" ".join(map(str, lst)) or "-1")
    def gen(r, big):
        a = r.randint(lo, rhi // 2); b = r.randint(a, min(rhi, a + r.randint(0, rhi)))
        hits = [x for x in range(lo, min(hi, 10**5) + 1) if test(x)][:60]
        n = r.choice(hits) if (hits and r.random() < .5) else r.randint(lo, hi)
        return f"{n}\n{a} {b}"
    Q(title, M, "Special numbers", "Easy", desc + " Print YES or NO for N on the first line, and on the second line all such numbers in the range [A, B] separated by spaces (or -1 if none).",
      sol, gen, inf="First line: N. Second line: A and B.", outf="Two lines.", cons=f"{lo} <= N <= {hi}, {lo} <= A <= B <= {rhi}", big=False, samples=[sample], tl=tl)

def strong(n): return n > 0 and sum(math.factorial(int(c)) for c in str(n)) == n
special("Strong Number", strong, "A Strong number equals the sum of the factorials of its digits (145 = 1! + 4! + 5!).", "145\n1 1000")
special("Pronic Number", lambda n: math.isqrt(n) * (math.isqrt(n) + 1) == n, "A Pronic number is the product of two consecutive integers k(k+1), e.g. 12 = 3 x 4.", "42\n1 50", lo=0)
special("Perfect Number", lambda n: n > 1 and sum(d + (n // d if d * d != n and d != 1 else 0) for d in range(1, math.isqrt(n) + 1) if n % d == 0) == n,
        "A Perfect number equals the sum of its proper divisors (6 = 1 + 2 + 3).", "28\n1 10000", hi=10**7, rhi=20000)
special("Automorphic Number", lambda n: str(n * n).endswith(str(n)), "An Automorphic number's square ends with the number itself (25^2 = 625).", "76\n1 1000", lo=0)
special("Neon Number", lambda n: sum(map(int, str(n * n))) == n, "A Neon number equals the sum of the digits of its square (9^2 = 81, 8 + 1 = 9).", "9\n0 100", lo=0)
special("Spy Number", lambda n: sum(map(int, str(n))) == math.prod(map(int, str(n))), "A Spy number has equal sum and product of digits (1124: 1+1+2+4 = 1x1x2x4 = 8).", "1124\n1 200")
special("Harshad Number", lambda n: n > 0 and n % sum(map(int, str(n))) == 0, "A Harshad (Niven) number is divisible by the sum of its digits (18 / 9 = 2).", "18\n10 30")
special("Disarium Number", lambda n: sum(int(c) ** (i + 1) for i, c in enumerate(str(n))) == n, "In a Disarium number, the sum of its digits raised to their positions equals the number (175 = 1 + 7^2 + 5^3).", "175\n1 100")
special("Kaprekar Number", lambda n: n == 1 or any(int(str(n * n)[:k] or 0) + int(str(n * n)[k:]) == n and int(str(n * n)[k:]) > 0 for k in range(1, len(str(n * n)))),
        "A Kaprekar number's square can be split into two parts that add up to the number, with the right part positive (45^2 = 2025, 20 + 25 = 45; 1 is also Kaprekar).", "45\n1 1000", hi=10**5, rhi=20000)

# ---------------------------------------------------------------- patterns
PT = "Pattern Programs"
def pat(title, sub, desc, fn, lo=1, hi=12, sample=4, diff="Easy"):
    Q(title, PT, sub, diff, desc + " Read N and print the pattern (do not print trailing spaces).", lambda s: "\n".join(x.rstrip() for x in fn(int(s))),
      g_num(lo, hi), kind="num", outf="The pattern.", cons=f"{lo} <= N <= {hi}", big=False, samples=[str(sample)], ntests=6)

pat("Right-Angled Star Triangle", "Star patterns", "Row i has i stars.", lambda n: ["*" * i for i in range(1, n + 1)])
pat("Inverted Star Triangle", "Star patterns", "Row i has N - i + 1 stars.", lambda n: ["*" * i for i in range(n, 0, -1)])
pat("Centered Star Pyramid", "Star patterns", "A pyramid of N rows: row i has N - i leading spaces and 2i - 1 stars.", lambda n: [" " * (n - i) + "*" * (2 * i - 1) for i in range(1, n + 1)])
pat("Star Diamond", "Star patterns", "A diamond of 2N - 1 rows: a centered pyramid of N rows followed by an inverted pyramid of N - 1 rows.",
    lambda n: [" " * (n - i) + "*" * (2 * i - 1) for i in list(range(1, n + 1)) + list(range(n - 1, 0, -1))], sample=3)
pat("Hollow Square", "Star patterns", "An N x N square with stars only on the border (spaces inside).",
    lambda n: ["*" * n if i in (0, n - 1) else ("*" + " " * (n - 2) + "*" if n > 1 else "*") for i in range(n)], sample=5)
pat("Solid Square of Stars", "Star patterns", "N rows of N stars each.", lambda n: ["*" * n] * n, sample=3)
pat("Increasing Number Triangle", "Number patterns", "Row i contains the numbers 1 to i written together (1, 12, 123, ...). N <= 9.", lambda n: ["".join(map(str, range(1, i + 1))) for i in range(1, n + 1)], hi=9)
pat("Repeated Number Triangle", "Number patterns", "Row i contains the digit i written i times (1, 22, 333, ...). N <= 9.", lambda n: [str(i) * i for i in range(1, n + 1)], hi=9)
pat("Inverted Number Triangle", "Number patterns", "Row i contains 1 to N - i + 1 written together (1234, 123, 12, 1 for N = 4). N <= 9.", lambda n: ["".join(map(str, range(1, i + 1))) for i in range(n, 0, -1)], hi=9)
pat("Reverse Countdown Triangle", "Number patterns", "Row i counts down from N - i + 1 to 1 (54321, 4321, 321, 21, 1 for N = 5). N <= 9.", lambda n: ["".join(map(str, range(i, 0, -1))) for i in range(n, 0, -1)], hi=9, sample=5)
pat("Floyd's Triangle", "Number patterns", "Row i contains i consecutive numbers continuing from the previous row, separated by spaces (1 / 2 3 / 4 5 6 ...).",
    lambda n: [" ".join(str(i * (i - 1) // 2 + j) for j in range(1, i + 1)) for i in range(1, n + 1)], hi=20)
pat("Binary Triangle", "Number patterns", "Row i has i digits; the digit in row i, column j is 1 when i + j is even, else 0 (1 / 01 / 101 / 0101).",
    lambda n: ["".join("1" if (i + j) % 2 == 0 else "0" for j in range(1, i + 1)) for i in range(1, n + 1)])
pat("Palindromic Number Pyramid", "Number patterns", "A centered pyramid: row i has N - i leading spaces, then 1 2 ... i ... 2 1 written together (N <= 9).",
    lambda n: [" " * (n - i) + "".join(map(str, range(1, i + 1))) + "".join(map(str, range(i - 1, 0, -1))) for i in range(1, n + 1)], hi=9)
pat("Number Rectangle 12345", "Number patterns", "N rows, each containing 1 2 ... N written together (N <= 9).", lambda n: ["".join(map(str, range(1, n + 1)))] * n, hi=9, sample=5)
pat("Shifting Number Rows", "Number patterns", "Row i (starting at 1) contains N consecutive numbers starting from i, written together (12345, 23456, ... for N = 5). N <= 9.",
    lambda n: ["".join(str(i + j) for j in range(n)) for i in range(1, n + 1)], hi=9, sample=5)
pat("Continuous Digit Rows", "Number patterns", "N rows of N digits. Digits run 1, 2, ..., 9, 1, 2, ... continuously across the rows (12345 / 67891 / 23456 ... for N = 5).",
    lambda n: ["".join(str((i * n + j) % 9 + 1) for j in range(n)) for i in range(n)], hi=12, sample=5)
pat("Alternating 1 0 Grid", "Number patterns", "N rows of N digits: the digit at row i, column j (both from 0) is 1 if i + j is even, else 0.",
    lambda n: ["".join("1" if (i + j) % 2 == 0 else "0" for j in range(n)) for i in range(n)], sample=5)
ALPH = string.ascii_uppercase
pat("Alphabet Pyramid", "Alphabet patterns", "A centered pyramid: row i has N - i leading spaces, then letters A..(i-th letter)..A (A / ABA / ABCBA). N <= 26.",
    lambda n: [" " * (n - i) + ALPH[:i] + ALPH[:i - 1][::-1] for i in range(1, n + 1)], hi=26, sample=3)
pat("Letter Rows AAAAA", "Alphabet patterns", "N rows of N letters; row i repeats the i-th letter of the alphabet (AAAAA, BBBBB, ...). N <= 26.", lambda n: [ALPH[i] * n for i in range(n)], hi=26, sample=5)
pat("Alphabet Triangle", "Alphabet patterns", "Row i contains the first i letters (A, AB, ABC, ...). N <= 26.", lambda n: [ALPH[:i] for i in range(1, n + 1)], hi=26, sample=5)
pat("Repeated Letter Triangle", "Alphabet patterns", "Row i contains the i-th letter written i times (A, BB, CCC, ...). N <= 26.", lambda n: [ALPH[i - 1] * i for i in range(1, n + 1)], hi=26, sample=5)
pat("Inverted Alphabet Triangle", "Alphabet patterns", "Row i contains the first N - i + 1 letters (ABCDE, ABCD, ... for N = 5). N <= 26.", lambda n: [ALPH[:i] for i in range(n, 0, -1)], hi=26, sample=5)
pat("Shifting Alphabet Rows", "Alphabet patterns", "Row i (from 0) contains N consecutive letters starting from the i-th letter, wrapping from Z to A (ABCDE, BCDEF, ...). N <= 26.",
    lambda n: ["".join(ALPH[(i + j) % 26] for j in range(n)) for i in range(n)], hi=26, sample=5)
pat("Continuous Alphabet Grid", "Alphabet patterns", "N + 1 rows of N letters written continuously A, B, ..., Z, A, B, ... (ABCDE / FGHIJ / ... for N = 5).",
    lambda n: ["".join(ALPH[(i * n + j) % 26] for j in range(n)) for i in range(n + 1)], hi=15, sample=5)
