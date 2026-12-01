# Раздел 1. Форматирование кода
#
# Приведите примеры нарушений PEP 8.
# Проверьте их с помощью pycodestyle или ЦАП.


# 1.1. E211 whitespace before '('
print (42)

# 1.2. E225 missing whitespace around operator
result=42

# 1.3. E231 missing whitespace after ','
values = [1,2]

# 1.4. E251 unexpected spaces around keyword / parameter equals
print(42, end= '')

# 1.5. E302 expected 2 blank lines, found 1
ready = True

def is_ready():
    return ready


# 1.6. E701 multiple statements on one line (colon)
if True: print(42)

# 1.7. E702 multiple statements on one line (semicolon)
first = 1; second = 2

# 1.8. E711 comparison to None should be 'if cond is None:'
value = None
if value == None:
    print(value)

# 1.9. E712 comparison to True should be 'if cond is True:' or 'if cond:'
if ready == True:
    print(ready)
