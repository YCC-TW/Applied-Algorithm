
import abc
import dataclasses
import datetime
import functools

# for solution
import heapq

@dataclasses.dataclass
@functools.total_ordering
class Book:
    """ A digital book that may be checked out. """
    id: int                 # unique book id number
    title: str              # human-readable title
    max_loans: int          # maximum number of concurrent loans allowed

    def __lt__(self, other):
        return self.id < other.id
    
    def __eq__(self, other):
        return self.id == other.id
    
    def __hash__(self):
        return hash(self.id)

@dataclasses.dataclass
@functools.total_ordering
class User:
    """ An end user who may check out one or more books. """
    id: int                 # unique user id number

    def __lt__(self, other):
        return self.id < other.id
    
    def __eq__(self, other):
        return self.id == other.id
    
    def __hash__(self):
        return hash(self.id)

@dataclasses.dataclass
@functools.total_ordering
class Loan:
    """ One particular loan of a book. """
    book: Book                  # the book that was checked out
    user: User                  # the user who checked out the book
    start: datetime.datetime    # when the loan started
    end: datetime.datetime      # when the loan expires

    def __lt__(self, other):
        return (self.book, self.user) < (other.book, other.user)
    
    def __eq__(self, other):
        return (self.book, self.user) == (other.book, other.user)
    
    def __hash__(self):
        return hash(self.book, self.user)

class AbstractCirculationManager(abc.ABC):
    @abc.abstractmethod
    def loan_count(self, book: Book):
        """ Return the current number of loans for the given book. """
        raise NotImplementedError

    @abc.abstractmethod
    def start_loan(self, loan: Loan):
        """ Register that a loan has started. """
        """ Raises ValueError if the book is already loaned out loan.book.max_loans times. """
        """ Raises ValueError if book.user already has an active loan for this book. """
        raise NotImplementedError
    
    @abc.abstractmethod
    def return_loan(self, loan: Loan):
        """ The user returns a loan before it expires. """
        """ Raises ValueError of loan is not an active loan. """
        raise NotImplementedError

    @abc.abstractmethod
    def expire_loans(self, current_time: datetime.datetime):
        """ End all loans that have expired. """
        """ Every active loan that ends at or before current_time is ended. """
        raise NotImplementedError

class BaselineCirculationManager(AbstractCirculationManager):
    def __init__(self):
        self._record = list()

    def loan_count(self, book: Book):
        count = 0
        for l in self._record:
            if l.book == book:
                count += 1
        return count

    def start_loan(self, loan: Loan):
        count = 0
        for l in self._record:
            if l == loan:
                raise ValueError('existence of identical loan record')
            else:
                count += 1
        if count == loan.book.max_loans:
            raise ValueError('exceeding loan limit')
        else:
            self._record.append(loan)
        return
    
    def return_loan(self, loan: Loan):
        if loan not in self._record:
            raise ValueError('invalid loan record')
        else:
            self._record.remove(loan)
        return

    def expire_loans(self, current_time: datetime.datetime):
        new_record = list()
        for l in self._record:
            if l.end > current_time:
                new_record.append(l)
        self._record = new_record
        return

class OptimizedCirculationManager(AbstractCirculationManager):
    def __init__(self):
        self._record = dict()
        self._loan_num = dict()

    def loan_count(self, book: Book):
        return self._loan_num.get(book, 0)

    def start_loan(self, loan: Loan):
        loan_hash = hash((loan.book, loan.user))
        if self.loan_count(loan.book) == loan.book.max_loans:
            raise ValueError('exceeding loan limit')
        elif loan_hash in self._record:
            raise ValueError('existence of identical loan record')
        else:
            self._record[loan_hash] = loan
            self._loan_num[loan.book] = self.loan_count(loan.book) + 1
        return
    
    def return_loan(self, loan: Loan):
        loan_hash = hash((loan.book, loan.user))
        if loan_hash in self._record:
            del self._record[loan_hash]
            self._loan_num[loan.book] = self.loan_count(loan.book) - 1
        else:
            raise ValueError('invalid loan record')
        return

    def expire_loans(self, current_time: datetime.datetime):
        temp = dict()
        temp.update(self._record)
        for l in temp.values():
            if l.end <= current_time:
                del self._record[hash((l.book, l.user))]
                self._loan_num[l.book] = self.loan_count(l.book) - 1
        return
    
