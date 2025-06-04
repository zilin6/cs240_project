import json
import random
import argparse

def generate_wvc_data(num_vertices, output_file):

    wvc_data = {}
    vertices = [str(i) for i in range(1, num_vertices + 1)]  

    for vertex in vertices:
        weight = random.randint(1, 10)
    
        neighbors = random.sample(vertices, random.randint(2, len(vertices) - 1))
        if vertex in neighbors:
            neighbors.remove(vertex)
        
        wvc_data[vertex] = {"weight": weight, "neighbors": neighbors}

    # Write the data to the output file
    with open(output_file, "w") as f:
        for key, value in wvc_data.items():
            f.write(f'"{key}"\t{json.dumps(value)}\n')

    print(f"WVC data successfully written to {output_file}")


if __name__ == "__main__":
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description="Generate WVC problem input data.")
    parser.add_argument("num_vertices", type=int, help="Number of vertices to generate.")
    parser.add_argument("--output_file", type=str, default="edges.json", 
                        help="Path to the output file (default: edges.json).")
    
    args = parser.parse_args()
    
    # Generate the WVC data
    generate_wvc_data(args.num_vertices, args.output_file)