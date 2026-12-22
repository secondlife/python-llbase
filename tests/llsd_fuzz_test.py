# $LicenseInfo:firstyear=2006&license=mit$
#
# Copyright (c) 2006-2009, Linden Research, Inc.
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.
# $/LicenseInfo$

from __future__ import print_function
from __future__ import division

from llbase import llsd
import copy
import string
import uuid
import unittest
from llbase.test import llsd_fuzz
from datetime import datetime, date
from itertools import islice

def is_nan(o):
    return isinstance(o, float) and o != o

class Base(unittest.TestCase):
    def setUp(self):
        self.lf = llsd_fuzz.LLSDFuzzer()
        self.lf2 = llsd_fuzz.LLSDFuzzer(self.lf.seed)


class Random(Base):
    def test_random_boolean(self):
        for i in range(10):
            rb = self.lf.random_boolean()
            self.assertTrue(isinstance(rb, bool))
            self.assertEqual(self.lf2.random_boolean(), rb)

    def test_random_integer(self):
        for i in range(10):
            self.assertTrue(llsd.is_integer(self.lf.random_integer()))

    def test_random_real(self):
        for i in range(10):
            self.assertTrue(isinstance(self.lf.random_real(), float))

    def test_random_uuid(self):
        for i in range(10):
            self.assertTrue(isinstance(self.lf.random_uuid(), uuid.UUID))

    def test_random_printable(self):
        self.assertEqual(len(self.lf.random_printable(100)), 100)
        for i in range(10):
            printed = self.lf.random_printable()
            self.assertTrue(isinstance(printed, str))
            for c in printed:
                self.assertTrue(c in string.printable)
                
    def test_random_unicode(self):
        for i in range(10):
            printed = self.lf.random_unicode()
            self.assertTrue(llsd.is_unicode(printed))

    def test_random_bytes(self):
        for i in range(10):
            length = 17 + i
            randbytes = self.lf.random_bytes(length)
            self.assertTrue(llsd.is_bytes(randbytes))
            self.assertEqual(len(randbytes), length)
            for index in range(len(randbytes)):
                i = randbytes[index:index+1]
                self.assertTrue(ord(i) >= 0)
                self.assertTrue(ord(i) < 256)            

    def test_random_binary(self):
        for i in range(10):
            self.assertTrue(isinstance(self.lf.random_binary(), llsd.binary))

    def test_random_uri(self):
        for i in range(10):
            self.assertTrue(isinstance(self.lf.random_uri(), llsd.uri))
            
    def test_random_date(self):
        for i in range(10):
            self.assertTrue(isinstance(self.lf.random_date(), datetime))

    def test_random_map(self):
        for i in range(10):
            generated = self.lf.random_map()
            self.assertTrue(isinstance(generated, dict))
            self.assertTrue(len(generated) > 0)
            # iterate through keys
            for k in generated:
                self.assertTrue(llsd.is_string(k))
                
    def test_random_array(self):
        for i in range(10):
            generated = self.lf.random_array()
            self.assertTrue(isinstance(generated, list))
            self.assertTrue(len(generated) > 0)


class Permute(Base):
    def permute(self, func, arg, size=100):
        perms = [func(arg) for x in range(size)]
        self.assertTrue(len(perms) == size)
        return perms

    def test_permute_undef(self):
        for i in self.permute(self.lf.permute_undef, True):
            self.assertTrue(i is None)

    def test_permute_boolean(self):
        for i in self.permute(self.lf.permute_boolean, True):
            self.assertTrue(isinstance(i, bool))

    def test_permute_integer(self):        
        for i in self.permute(self.lf.permute_integer, 1):
            self.assertTrue(llsd.is_integer(i))

    def test_permute_real(self):
        for i in self.permute(self.lf.permute_real, 1.0):
            self.assertTrue(isinstance(i, float))
            
    def test_permute_uuid(self):
        for i in self.permute(self.lf.permute_uuid, uuid.UUID(int=0)):
            self.assertTrue(isinstance(i, uuid.UUID))
            
    def test_permute_string(self):
        for i in self.permute(self.lf.permute_string, 'abc'):
            self.assertTrue(llsd.is_string(i))
        for i in self.permute(self.lf.permute_string, u'abc'):
            self.assertTrue(llsd.is_string(i))
    
    def test_permute_binary(self):
        for i in self.permute(self.lf.permute_binary, llsd.binary(b'123')):
            self.assertTrue(isinstance(i, llsd.binary))

    def test_permute_date(self):
        for i in self.permute(self.lf.permute_date, datetime.now()):
            self.assertTrue(isinstance(i, (date,datetime)))
        # try and trigger that OverflowError
        for i in self.permute(self.lf.permute_date, date.max):
            self.assertTrue(isinstance(i, (date, datetime)), repr(i))
  
    def test_permute_uri(self):
        for i in self.permute(self.lf.permute_uri, llsd.uri('abc')):
            self.assertTrue(isinstance(i, llsd.uri))
            
    def test_permute_map(self):
        for i in self.permute(self.lf.permute_map, {'a':'b'}):
            self.assertTrue(isinstance(i, dict))

    def test_permute_array(self):
        for i in self.permute(self.lf.permute_array, [1,2]):
            self.assertTrue(isinstance(i, (list, tuple)), repr(i))

            
            

class Fuzz(Base):
    type_map = None
    def recursive_type_check(self, obj):
        """ Verifies that the object contains only types that
        are legal llsd inputs."""
        if self.type_map is None:
            self.type_map = llsd.LLSDXMLFormatter().type_map
        self.assertTrue(type(obj) in self.type_map, repr(obj))
        if not llsd.is_string(obj):
            try:
                for x in obj:
                    self.recursive_type_check(x)
            except TypeError:
                pass  # not iterable
                
                
    def contains_nan(self, obj):
        """ Returns true if the object has a NaN value somewhere in it."""
        if is_nan(obj):
            return True
        if not llsd.is_string(obj):
            try:
                for x in obj:
                    if self.contains_nan(x):
                        return True
            except TypeError:
                pass  # not iterable
        return False
                
    # contains every type we should be expected to deal with
    base_obj = {'a':True, 
                'c': [1,2,3.0], 
                'd': datetime.now(),
                'e':(1,2,3, 'j', u'y'),
                'f':date.today(),
                'g':uuid.UUID(int=1),
                'h':llsd.binary(b'hi'),
                'i':llsd.uri('http://www.example.com')}

    def test_structure_fuzz(self):
         for i in range(10):
            fuzzed = list(islice(self.lf.structure_fuzz(self.base_obj), 200))
            self.assertTrue(len(fuzzed) == 200)
            for f in fuzzed:
                self.recursive_type_check(f)
                
    def test_determinisim(self):
        base_obj = list(range(10))
        seed = self.lf.seed
        fuzzed_1 = list(islice(self.lf.structure_fuzz(base_obj), 1000))

        self.lf = llsd_fuzz.LLSDFuzzer(seed)
        fuzzed_2 = list(islice(self.lf.structure_fuzz(base_obj), 1000))
        
        if not fuzzed_1 != fuzzed_2:
            for i,v in enumerate(fuzzed_1):
                # nan is never equal to nan, so we have to exclude
                # items that differ solely because they happen to contain nan
                if v != fuzzed_2[i]:
                    if self.contains_nan(v):
                        continue
                    else:
                        self.assertEqual(v, fuzzed_2[i])
    
        
    def test_unrecognized_type(self):
        fuzz_it = self.lf.structure_fuzz(set())
        try:
            next(fuzz_it)
        except KeyError as e:
            pass
            
    def test_unmodified(self):
        copy_of_base_obj = copy.deepcopy(self.base_obj)
        fuzz_it = self.lf.structure_fuzz(copy_of_base_obj)
        list(islice(fuzz_it, 500))
        self.assertEqual(copy_of_base_obj, self.base_obj)

    def _string_fuzz_tester(self, func_name):
        seed = self.lf.seed
        quantity = 500
        func = getattr(self.lf, func_name)
        fuzzed = list(islice(func(self.base_obj), quantity))
        self.assertTrue(len(fuzzed) == quantity)
        empties = 0
        for f in fuzzed:
            self.assertTrue(llsd.is_bytes(f))
            if len(f) == 0:
                empties += 1
        # no more than 1% should be zero-length
        self.assertTrue(empties < quantity/100.0,
                     "%s zero-length strings, using seed %r" % (empties, self.lf.seed))
    
        # determinism
        self.lf = llsd_fuzz.LLSDFuzzer(seed)
        func = getattr(self.lf, func_name)
        fuzzed2 = list(islice(func(self.base_obj), quantity))
        if not fuzzed == fuzzed2:
            for i,v in enumerate(fuzzed):
                self.assertEqual(v, fuzzed2[i])
        
    def test_binary_fuzz(self):
        self._string_fuzz_tester('binary_fuzz')

    def test_xml_fuzz(self):
        self._string_fuzz_tester('xml_fuzz')
        
    def test_notation_fuzz(self):
        self._string_fuzz_tester('notation_fuzz')


def show_permuted():
    lf = llsd_fuzz.LLSDFuzzer()
    print("seed", lf.seed)
    ft = lf.structure_fuzz(Fuzz.base_obj)
    for i in range(10000):
        x = next(ft)
        import pprint
        pprint.pprint(x)
        print()
        print("---------------------")
            
def run_profile():
    def time_test():
        lf = llsd_fuzz.LLSDFuzzer()
        ft = lf.structure_fuzz(Fuzz.base_obj)
        for i in range(10000):
            x = next(ft)

    import cProfile, pstats
    prof = cProfile.Profile()
    prof = prof.runctx("time_test()", globals(), locals())
    stats = pstats.Stats(prof)
    stats.sort_stats("time")
    stats.print_stats(20)

if __name__ == '__main__':
    unittest.main()
