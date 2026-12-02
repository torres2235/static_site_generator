import os
import shutil

def static_to_public(source: str, destination: str):
    if os.path.exists(destination):
        shutil.rmtree(destination)
    print(f"copying {source} to {destination} ...")
    os.mkdir(destination)
    directory_contents = os.listdir(source)

    for file in directory_contents:
        curr_source = os.path.join(source, file)
        curr_destination = os.path.join(destination, file)
        print(f"looking at file {curr_source} ...")
        if not os.path.isfile(curr_source):
            print(f"entering {curr_source} ...")
            static_to_public(curr_source, curr_destination)
        else:
            try:
                print(f"copied {curr_source} into {destination}")
                shutil.copy(curr_source, destination)
            except:
                print("error occured while copying file")

    