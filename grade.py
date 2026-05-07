
from gggg import *

a = Assignment(20, 10)
s = State(a)

horizontal_rule()

s.reject_if_missing_contributors()
s.reject_if_starter_contributors()

s.reject_unless_files_exist(['circulation.py',
                             'circulation_test.py'])

s.reject_if_file_unchanged('circulation.py',
                           '54ecb3be162945ef208011b6a8e90d2aa66b7b48eb1bf3e5cf3eee37c36478ea')

s.reject_if_file_changed('circulation_test.py',
                         '71c774ffebcb0403096a15c018c7fdfd292523019e6c1521bd345a848a1ab0b1')

s.reject_if_file_changed('Makefile',
                         '47371e693fa41dd29e3d05b0eeb939a23f966dd3a0ee0c920a48826158b2ffa0')
s.reject_if_file_changed('gggg.py',
                         '06c7be2a3446796b0909674f5ca55af31af36f487eb77411a5eba3b08049e750')

s.reject_unless_python_loads('circulation.py')

s.string_removed_test('TODO comments removed', 1, 'TODO', ['circulation.py'])

s.unittest_test('circulation_test.TestCirculation.test_book', 1)
s.unittest_test('circulation_test.TestCirculation.test_user', 1)
s.unittest_test('circulation_test.TestCirculation.test_loan', 1)

s.unittest_test('circulation_test.TestCirculation.test_baseline_loan_count', 2)
s.unittest_test('circulation_test.TestCirculation.test_baseline_start_loan_exceptions', 2)
s.unittest_test('circulation_test.TestCirculation.test_baseline_return_loan_exceptions', 2)
s.unittest_test('circulation_test.TestCirculation.test_baseline_expire_loans', 2)

s.unittest_test('circulation_test.TestCirculation.test_optimized_loan_count', 2)
s.unittest_test('circulation_test.TestCirculation.test_optimized_start_loan_exceptions', 2)
s.unittest_test('circulation_test.TestCirculation.test_optimized_return_loan_exceptions', 2)
s.unittest_test('circulation_test.TestCirculation.test_optimized_expire_loans', 2)

s.summarize()
