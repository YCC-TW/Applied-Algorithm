#! /usr/bin/env python3

import argparse
import circulation
import datetime
import random
import time

# hardcode the random number seed so that timing data is reproducible
SEED = 533

CONSTANT_FACTOR = 5

def benchmark(n: int, baseline: bool):
    # create circulation manager
    if baseline:
        cm = circulation.BaselineCirculationManager()
        manager_name = 'baseline'
    else:
        cm = circulation.OptimizedCirculationManager()
        manager_name = 'optimized'

    print(f'benchmarking {manager_name} with n={n}...')

    # create n books
    books = [circulation.Book(i, f'Book {i}', CONSTANT_FACTOR * n) for i in range(n)]

    # create n users with different IDs
    users = [circulation.User(i + n) for i in range(n)]

    # default start and end times
    start = datetime.datetime(2024, 1, 1)
    end = datetime.datetime(2024, 1, 2)

    # expiration dates for phase 3 below; create these before starting the timer
    expirations = [start + datetime.timedelta(milliseconds=i) for i in range(n)]

    # start performance timer
    timer_start = time.perf_counter()

    # first phase: each user loans CONSTANT_FACTOR distinct books
    loans = []
    for user in users:
        for book in random.sample(books, CONSTANT_FACTOR):
            loan = circulation.Loan(book, user, start, end)
            loans.append(loan)

            cm.start_loan(loan)

    # second phase: return the loans in random order
    random.shuffle(loans)
    for loan in loans:
        cm.return_loan(loan)

    # third phase: expire stress test; create many loans with different expiration
    # dates
    for user in users:
        loan = circulation.Loan(books[0], user, start, random.choice(expirations))
        cm.start_loan(loan)

    # fourth phase: expire loans in chronological order one step at a time
    for expiration in expirations:
        cm.expire_loans(expiration)

    # stop timer
    timer_end = time.perf_counter()

    elapsed_time = timer_end - timer_start

    print(f'elapsed time = {elapsed_time} seconds')

def main():
    parser = argparse.ArgumentParser(
        prog='benchmark.py',
        description='Run circulation manager benchnmark and collect runtime data'
    )
    parser.add_argument('-b', '--baseline', action='store_true')
    parser.add_argument('-o', '--optimized', action='store_true')
    parser.add_argument('n')

    args = parser.parse_args()

    if args.baseline and args.optimized:
        print('error: supply only one of --baseline and --optimized, not both')
        return 1
    
    if (not args.baseline) and (not args.optimized):
        print('error: supply one of --baseline or --optimized')
        return 1
    
    try:
        n = int(args.n)
    except ValueError:
        print(f'error: n must be an int, but found "{args.n}"')
        return 1
    if n <= 0:
        print(f'error: n must be positive, but found {n}')
        return 1
    
    benchmark(n, args.baseline)

if __name__ == '__main__':
    main()
