def get_data():
    f = open("names.txt")
    names = f.read()
    names =names.split()
    print(names)
    return names
get_data()





