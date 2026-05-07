
import datetime
import unittest

import circulation

class TestCirculation(unittest.TestCase):

    def test_book(self):
        b1 = circulation.Book(0, 'Data Structures and Algorithms in Python', 5)
        self.assertEqual(b1.id, 0)
        self.assertEqual(b1.title, 'Data Structures and Algorithms in Python')
        self.assertEqual(b1.max_loans, 5)

        b2 = circulation.Book(1, 'Introduction to Algorithms', 10)
        self.assertEqual(b2.id, 1)
        self.assertEqual(b2.title, 'Introduction to Algorithms')
        self.assertEqual(b2.max_loans, 10)

    def test_user(self):
        u1 = circulation.User(7)
        self.assertEqual(u1.id, 7)        

        u2 = circulation.User(101)
        self.assertEqual(u2.id, 101)        

    def test_loan(self):
        b1 = circulation.Book(0, 'Data Structures and Algorithms in Python', 5)
        u1 = circulation.User(7)
        l1 = circulation.Loan(b1,
                              u1,    
                              datetime.datetime(2024, 1, 1, 1),
                              datetime.datetime(2024, 1, 1, 2))
        self.assertIs(l1.book, b1)
        self.assertIs(l1.user, u1)
        self.assertEqual(l1.start, datetime.datetime(2024, 1, 1, 1))
        self.assertEqual(l1.end, datetime.datetime(2024, 1, 1, 2))

        b2 = circulation.Book(1, 'Introduction to Algorithms', 10)
        u2 = circulation.User(101)
        l2 = circulation.Loan(b2,
                              u2,
                              datetime.datetime(2024, 2, 1, 13),
                              datetime.datetime(2024, 2, 1, 14))
        self.assertIs(l2.book, b2)
        self.assertIs(l2.user, u2)
        self.assertEqual(l2.start, datetime.datetime(2024, 2, 1, 13))
        self.assertEqual(l2.end, datetime.datetime(2024, 2, 1, 14))

    def _test_happy_paths(self, acm: circulation.AbstractCirculationManager):
        """ Routine sequence of operations that all work. """

        b1 = circulation.Book(0, 'Data Structures and Algorithms in Python', 5)
        b2 = circulation.Book(1, 'Introduction to Algorithms', 10)
        b3 = circulation.Book(2, 'Introduction to the Theory of Computation', 3)

        users = [circulation.User(id) for id in range(10)]

        start = datetime.datetime(2024, 2, 1, 13)
        end = datetime.datetime(2024, 2, 1, 14)

        self.assertEqual(acm.loan_count(b1), 0)
        self.assertEqual(acm.loan_count(b2), 0)
        self.assertEqual(acm.loan_count(b3), 0)

        l1 = circulation.Loan(b2, users[0], start, end)
        acm.start_loan(l1)
        self.assertEqual(acm.loan_count(b1), 0)
        self.assertEqual(acm.loan_count(b2), 1)
        self.assertEqual(acm.loan_count(b3), 0)

        l2 = circulation.Loan(b2, users[1], start, end)
        acm.start_loan(l2)
        self.assertEqual(acm.loan_count(b1), 0)
        self.assertEqual(acm.loan_count(b2), 2)
        self.assertEqual(acm.loan_count(b3), 0)

        l3 = circulation.Loan(b3, users[2], start, end)
        acm.start_loan(l3)
        self.assertEqual(acm.loan_count(b1), 0)
        self.assertEqual(acm.loan_count(b2), 2)
        self.assertEqual(acm.loan_count(b3), 1)

        l4 = circulation.Loan(b1, users[3], start, end)
        acm.start_loan(l4)
        self.assertEqual(acm.loan_count(b1), 1)
        self.assertEqual(acm.loan_count(b2), 2)
        self.assertEqual(acm.loan_count(b3), 1)

        l5 = circulation.Loan(b2, users[4], start, end)
        acm.start_loan(l5)
        self.assertEqual(acm.loan_count(b1), 1)
        self.assertEqual(acm.loan_count(b2), 3)
        self.assertEqual(acm.loan_count(b3), 1)

        l6 = circulation.Loan(b2, users[5], start, end)
        acm.start_loan(l6)
        self.assertEqual(acm.loan_count(b1), 1)
        self.assertEqual(acm.loan_count(b2), 4)
        self.assertEqual(acm.loan_count(b3), 1)

        acm.return_loan(l3)
        self.assertEqual(acm.loan_count(b1), 1)
        self.assertEqual(acm.loan_count(b2), 4)
        self.assertEqual(acm.loan_count(b3), 0)

        acm.return_loan(l1)
        self.assertEqual(acm.loan_count(b1), 1)
        self.assertEqual(acm.loan_count(b2), 3)
        self.assertEqual(acm.loan_count(b3), 0)

        acm.return_loan(l4)
        self.assertEqual(acm.loan_count(b1), 0)
        self.assertEqual(acm.loan_count(b2), 3)
        self.assertEqual(acm.loan_count(b3), 0)

        acm.return_loan(l6)
        self.assertEqual(acm.loan_count(b1), 0)
        self.assertEqual(acm.loan_count(b2), 2)
        self.assertEqual(acm.loan_count(b3), 0)

        acm.return_loan(l5)
        self.assertEqual(acm.loan_count(b1), 0)
        self.assertEqual(acm.loan_count(b2), 1)
        self.assertEqual(acm.loan_count(b3), 0)

        acm.return_loan(l2)
        self.assertEqual(acm.loan_count(b1), 0)
        self.assertEqual(acm.loan_count(b2), 0)
        self.assertEqual(acm.loan_count(b3), 0)

    def _test_start_loan_exceptions(self, acm: circulation.AbstractCirculationManager):
        b1 = circulation.Book(0, 'Data Structures and Algorithms in Python', 2)
        start = datetime.datetime(2024, 2, 1, 13)
        end = datetime.datetime(2024, 2, 1, 14)
        users = [circulation.User(id) for id in range(3)]

        l1 = circulation.Loan(b1, users[0], start, end)
        acm.start_loan(l1)

        # same user tries to loan again
        l2 = circulation.Loan(b1, users[0], start, end)
        with self.assertRaises(ValueError):
            acm.start_loan(l2)

        # try to exceed max_loans
        # b1 is already loaned out once
        l2 = circulation.Loan(b1, users[1], start, end)
        acm.start_loan(l2)
        # now loaned out twice

        l3 = circulation.Loan(b1, users[2], start, end)
        # try to loan out a third time
        with self.assertRaises(ValueError):
            acm.start_loan(l3)

    def _test_return_loan_exceptions(self, acm: circulation.AbstractCirculationManager):
        b1 = circulation.Book(0, 'Data Structures and Algorithms in Python', 100)
        users = [circulation.User(id) for id in range(100)]
        start = datetime.datetime(2024, 1, 1, 1)
        end = datetime.datetime(2024, 1, 1, 14)

        l1 = circulation.Loan(b1, users[0], start, end)
        # forget to call acm.create_loan(l1)
        with self.assertRaises(ValueError):
            acm.return_loan(l1)

        acm.start_loan(l1)

        l2 = circulation.Loan(b1, users[1], start, end)
        # return the wrong loan
        with self.assertRaises(ValueError):
            acm.return_loan(l2)

        # returning l1 works without exception
        acm.return_loan(l1)

    def _test_expire_loans(self, acm: circulation.AbstractCirculationManager):
        # alternating list of 50 loans that expire on 2024-01-02,
        # and 50 that expire on 2024-01-03
        b1 = circulation.Book(0, 'Data Structures and Algorithms in Python', 100)
        users = [circulation.User(id) for id in range(100)]
        start = datetime.datetime(2024, 1, 1)
        early_end = datetime.datetime(2024, 1, 2)
        late_end = datetime.datetime(2024, 1, 3)
        i = 0
        for j in range(50):
            acm.start_loan(circulation.Loan(b1, users[i], start, early_end))
            i += 1
            acm.start_loan(circulation.Loan(b1, users[i], start, late_end))
            i += 1

        self.assertEqual(acm.loan_count(b1), 100)

        acm.expire_loans(early_end)
        self.assertEqual(acm.loan_count(b1), 50)

        acm.expire_loans(late_end)
        self.assertEqual(acm.loan_count(b1), 0)

    # baseline implementation

    def test_baseline_loan_count(self):
        self._test_happy_paths(circulation.BaselineCirculationManager())

    def test_baseline_start_loan_exceptions(self):
        self._test_start_loan_exceptions(circulation.BaselineCirculationManager())

    def test_baseline_return_loan_exceptions(self):
        self._test_start_loan_exceptions(circulation.BaselineCirculationManager())

    def test_baseline_expire_loans(self):
        self._test_expire_loans(circulation.BaselineCirculationManager())

    # optimized implementation

    def test_optimized_loan_count(self):
        self._test_happy_paths(circulation.OptimizedCirculationManager())

    def test_optimized_start_loan_exceptions(self):
        self._test_start_loan_exceptions(circulation.OptimizedCirculationManager())

    def test_optimized_return_loan_exceptions(self):
        self._test_start_loan_exceptions(circulation.OptimizedCirculationManager())

    def test_optimized_expire_loans(self):
        self._test_expire_loans(circulation.OptimizedCirculationManager())

if __name__ == '__main__':
    unittest.main()
