# Uma Overall Coding Dump — conversion report

The dump had about 700 entries. After merging repeats and leaving out questions already in the bank, **202 new questions** were added (pack file `seed/packs/uma_dump_pack.json`). Every question has sample + hidden test cases; 22 advanced questions were cross-checked against a brute-force solution on 200 random inputs each.

## How the dump was cleaned

| What | Examples | Result |
|---|---|---|
| Same list repeated 2–4 times | the 15 array problems, 16 string problems and 15 matrix problems appear several times | kept once |
| Same task with a different loop | print 1 to 10 / 1 to N / N to 1 using for, while and do-while; factorial, sum of N numbers, table with each loop | one question each (students can practise any loop) |
| Same output, different algorithm | bubble / selection / insertion / merge / quick sort; naive / KMP / Rabin-Karp / Boyer-Moore; recursive vs iterative factorial, Fibonacci, power, binary search, palindrome | one question each; the statement asks students to try the techniques |
| Already in the bank (96 questions) | sum of digits, reverse number, prime, GCD/LCM, Armstrong, leap year, second largest, missing number, remove duplicates, rotate array, leaders, majority element, Kadane, stock buy-sell, trapping rain water, sort 0/1/2, spiral matrix, rotate matrix 90°, matrix multiplication, anagram, palindrome string, character frequency, count words, toggle case, string compression / decompression, longest substring without repeating, longest palindromic substring/subsequence, LCS, edit distance, word break, LIS, count inversions, balanced brackets, sliding-window maximum, merge intervals, range-sum queries, equilibrium index, diagonal difference, ATM notes, Kth largest, binary search first occurrence | not repeated |
| Several tiny tasks on the same data | count positive / negative / zero / even / odd; counts of vowels, digits, spaces, upper/lower case; first/last occurrence and count; prefix and suffix sums; row and column sums | combined into one question that prints all values |
| Cannot be checked automatically | display your name / college / branch / timetable / family members / favourite quote; restaurant menu; branch-code menu | replaced by input-based versions (student bio-data, date format, day/month name, calculator, ATM menu) |
| Incomplete entries | "Ss", "S", empty numbered lines | ignored |

## Questions added, by topic and sub-category

### Arrays › Array operations (insert / delete / update) (4)
- Insert an Element at a Position (Easy)
- Delete an Element at a Position (Easy)
- Delete All Occurrences of a Value (Easy)
- Replace a Value (Easy)

### Arrays › Basic calculations (3)
- Sum and Average of an Array (Easy)
- Sums of Positive, Negative, Even and Odd Elements (Easy)
- Prefix and Suffix Sums (Easy)

### Arrays › Comparison problems (5)
- Are Two Arrays Equal? (Easy)
- Intersection of Two Arrays (Easy)
- Union of Two Arrays (Easy)
- Difference of Two Arrays (Easy)
- Find the Extra Element (Easy)

### Arrays › Frequency / counting (6)
- Count Positive, Negative, Zero, Even and Odd (Easy)
- Count Primes in an Array (Easy)
- Frequency of Each Element (Easy)
- Duplicate Elements (Easy)
- Unique Elements (Easy)
- Most and Least Frequent Element (Easy)

### Arrays › Hashing (4)
- Longest Consecutive Sequence (Medium)
- Smallest Missing Positive Integer (Medium)
- Repeating and Missing Number (Medium)
- Top K Frequent Elements (Medium)

### Arrays › Heaps (1)
- Median of a Running Data Stream (Hard)

### Arrays › Introduction to arrays (3)
- Index Positions of an Element (Easy)
- First, Middle and Last Elements (Easy)
- Elements at Even and Odd Indices (Easy)

### Arrays › Prefix techniques (1)
- Product of Array Except Self (Medium)

### Arrays › Rearrangement (3)
- Move Zeros to the End (Easy)
- Negatives to the Left (Stable) (Easy)
- Alternate Positive and Negative (Medium)

### Arrays › Reversing and rotation (2)
- Reverse an Array (Easy)
- Swap Adjacent Pairs (Easy)

### Arrays › Searching problems (2)
- First Occurrence, Last Occurrence and Count (Easy)
- Is the Array Sorted? (Easy)

### Arrays › Sub-array problems (4)
- Subarray with Given Sum (Medium)
- Minimum Difference Between Two Elements (Easy)
- Maximum Product Subarray (Medium)
- Maximum Circular Subarray Sum (Medium)

### Arrays › Two pointers (1)
- Count Triplets with a Given Sum (Medium)

### Basics & I/O › Assignment and arithmetic operators (11)
- Arithmetic Operations (Easy)
- Area and Circumference of a Circle (Easy)
- Rectangle Area and Perimeter (Easy)
- Area of a Triangle (Easy)
- Total and Average Marks (Easy)
- Simple Interest and Total Amount (Easy)
- Temperature Converter (Easy)
- Days to Weeks and Days (Easy)
- Swap Two Numbers (Easy)
- Shopping Bill (Easy)
- Monthly and Annual Salary (Easy)

### Basics & I/O › Logical operators (&&, ||) (3)
- Scholarship Eligibility (Easy)
- Placement Eligibility (Easy)
- Blood Donation Eligibility (Easy)

### Basics & I/O › Loops (for / while / do-while) (11)
- Print 1 to N (Easy)
- Print N to 1 (Easy)
- Even and Odd Numbers up to N (Easy)
- Multiplication Table (Easy)
- Divisible by Both 3 and 5 up to N (Easy)
- Sum of Natural, Even and Odd Numbers (Easy)
- Factorial of N (Easy)
- Squares and Cubes up to N (Easy)
- Multiples of K up to N (Easy)
- ASCII Values of A to Z (Easy)
- Power of a Number (Easy)

### Basics & I/O › Loops (while / do-while with sentinel) (1)
- Read Numbers Until 0 (Easy)

### Basics & I/O › Nested loops (1)
- Multiplication Tables 1 to N (Easy)

### Basics & I/O › Output with printf (1)
- Hello, World! (Easy)

### Basics & I/O › Selection statements (7)
- Even or Odd (Easy)
- Positive, Negative or Zero (Easy)
- Largest and Smallest of Three (Easy)
- Vowel or Consonant (Easy)
- Divisible by 3 and 5 (Easy)
- Classify a Character (Easy)
- Grade from Marks (Easy)

### Basics & I/O › Structures and records (2)
- Student Result Sheet (Easy)
- Employee Bonus and Revised Salary (Easy)

### Basics & I/O › Variables, data types and scanf (3)
- Read and Display Different Data Types (Easy)
- Student Bio-data (Easy)
- Display Date in DD/MM/YYYY (Easy)

### Basics & I/O › switch statement (4)
- Day of the Week (Easy)
- Month Name (Easy)
- Simple Calculator (Easy)
- ATM Menu Simulation (Easy)

### Bit Manipulation › Frequency / counting (1)
- Single Number (Others Appear Twice) (Easy)

### Dynamic Programming › Sub-array problems (1)
- Maximum Sum of Non-Adjacent Elements (Medium)

### Graphs › Advanced matrix problems (1)
- Flood Fill (Medium)

### Math › Divide and conquer (1)
- Fast Exponentiation (a^n mod 10^9+7) (Medium)

### Math › Number programs (11)
- Count the Digits (Easy)
- Product of Digits (Easy)
- Sum of First and Last Digit (Easy)
- Swap First and Last Digits (Easy)
- Even and Odd Digits Count (Easy)
- Sum of Even and Odd Digits (Easy)
- Fibonacci Series (Easy)
- Is It a Fibonacci Number? (Easy)
- Count Factors of a Number (Easy)
- N-th Prime Number (Medium)
- Perfect Square Check (Easy)

### Math › Special numbers (9)
- Strong Number (Easy)
- Pronic Number (Easy)
- Perfect Number (Easy)
- Automorphic Number (Easy)
- Neon Number (Easy)
- Spy Number (Easy)
- Harshad Number (Easy)
- Disarium Number (Easy)
- Kaprekar Number (Easy)

### Matrix › 2-D array basics (1)
- Matrix Sum, Maximum and Minimum (Easy)

### Matrix › Advanced matrix problems (6)
- Saddle Point of a Matrix (Medium)
- Sparse Matrix Check (Easy)
- Magic Square Check (Easy)
- Row with Maximum Number of 1s (Medium)
- Sub-matrix Sum Queries (2-D Prefix Sums) (Hard)
- Largest Square of 1s (Hard)

### Matrix › Diagonal operations (2)
- Upper and Lower Triangle Elements (Easy)
- Interchange the Two Diagonals (Easy)

### Matrix › Matrix operations (4)
- Matrix Addition and Subtraction (Easy)
- Transpose of a Matrix (Easy)
- Symmetric Matrix Check (Easy)
- Matrix Type Checks (Easy)

### Matrix › Matrix traversals (4)
- Boundary Elements and Their Sum (Easy)
- Snake (Zigzag Row) Order (Easy)
- Column-wise Wave Order (Easy)
- Diagonal Traversal (Medium)

### Matrix › Row and column modification (2)
- Swap Two Rows (Easy)
- Flip a Matrix Horizontally and Vertically (Easy)

### Matrix › Row and column operations (3)
- Row Sums and Column Sums (Easy)
- Largest and Smallest in Each Row (Easy)
- Row and Column with Maximum Sum (Easy)

### Matrix › Searching and frequency (1)
- Positions of an Element in a Matrix (Easy)

### Pattern Programs › Alphabet patterns (7)
- Alphabet Pyramid (Easy)
- Letter Rows AAAAA (Easy)
- Alphabet Triangle (Easy)
- Repeated Letter Triangle (Easy)
- Inverted Alphabet Triangle (Easy)
- Shifting Alphabet Rows (Easy)
- Continuous Alphabet Grid (Easy)

### Pattern Programs › Number patterns (11)
- Increasing Number Triangle (Easy)
- Repeated Number Triangle (Easy)
- Inverted Number Triangle (Easy)
- Reverse Countdown Triangle (Easy)
- Floyd's Triangle (Easy)
- Binary Triangle (Easy)
- Palindromic Number Pyramid (Easy)
- Number Rectangle 12345 (Easy)
- Shifting Number Rows (Easy)
- Continuous Digit Rows (Easy)
- Alternating 1 0 Grid (Easy)

### Pattern Programs › Star patterns (6)
- Right-Angled Star Triangle (Easy)
- Inverted Star Triangle (Easy)
- Centered Star Pyramid (Easy)
- Star Diamond (Easy)
- Hollow Square (Easy)
- Solid Square of Stars (Easy)

### Recursion & Backtracking › Sub-string problems (2)
- All Distinct Subsequences (Medium)
- All Distinct Permutations (Medium)

### Searching › Binary search (2)
- Peak of a Mountain Array (Medium)
- Median of Two Sorted Arrays (Hard)

### Searching › Divide and conquer (1)
- Closest Pair of Points (Hard)

### Searching › Searching in matrices (1)
- Search in a Row- and Column-Sorted Matrix (Medium)

### Sorting › Sorting algorithms (2)
- Sort an Array (Ascending and Descending) (Easy)
- Sort Only the Positive Elements (Easy)

### Stacks & Queues › Stack applications (2)
- Remove Adjacent Duplicate Pairs (Medium)
- Evaluate a Postfix Expression (Medium)

### Strings › Advanced string algorithms (12)
- All Occurrences of a Pattern (KMP) (Hard)
- Anagram Indices of a Pattern (Medium)
- Palindrome After Removing at Most One Character (Medium)
- Wildcard Pattern Matching (Hard)
- Regular Expression Matching (Hard)
- Minimum Window Substring (Hard)
- Longest Repeating Substring (Hard)
- Group Anagrams (Medium)
- Isomorphic Strings (Easy)
- Compare Version Numbers (Medium)
- Prefix Search with a Trie (Hard)
- Multiply Two Large Numbers (Medium)

### Strings › Character counting (2)
- Character Counts in a String (Easy)
- Count Words Starting with a Vowel (Easy)

### Strings › Introduction to strings (2)
- Characters at Even and Odd Indices (Easy)
- First, Middle and Last Character (Easy)

### Strings › Pattern-based string problems (4)
- Duplicate and Unique Characters (Easy)
- First Non-Repeating and First Repeating Character (Easy)
- Remove Consecutive Duplicates (Easy)
- Rotation of Another String (Easy)

### Strings › Searching and sorting (5)
- Longest Word in a Sentence (Easy)
- Find a Substring (Easy)
- Occurrences of a Character (Easy)
- Sort the Characters of a String (Easy)
- Sort Names Alphabetically (Easy)

### Strings › String modification (6)
- Reverse a String (Easy)
- Reverse Each Word (Easy)
- Reverse the Order of Words (Easy)
- Remove All Occurrences of a Character (Easy)
- Replace a Character (Easy)
- Remove Duplicate Characters (Easy)

### Strings › String validation (3)
- Compare Two Strings (Easy)
- Starts With and Ends With (Easy)
- String Content Check (Easy)

### Strings › Sub-string problems (4)
- All Substrings (Easy)
- Longest Common Prefix (Easy)
- Longest Common Substring (Medium)
- Is C an Interleaving (Shuffle) of A and B? (Hard)
