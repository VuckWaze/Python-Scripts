import argparse

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('-a', '--argument', action='store_true')
    parser.add_argument('-b', '--bargument', action='store_true')
    args = parser.parse_args()
    
    print(args, type(args))

    if args.argument:
        print("a flagged!")
    if args.bargument:
        print("b flagged!")
