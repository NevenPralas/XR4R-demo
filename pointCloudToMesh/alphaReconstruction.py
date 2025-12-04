#!/usr/bin/env python3
import open3d as o3d
import numpy as np
import sys
import os
import time

def create_mesh_from_pointcloud(input_file, output_file="mesh_output.ply", alpha=0.03):
    """Create mesh from point cloud using Alpha Shapes method"""
    
    if not os.path.exists(input_file):
        print(f"File {input_file} does not exist!")
        return False
    
    print(f"Processing {input_file}...")
    print(f"Using Alpha Shapes reconstruction with alpha={alpha}")
    
    try:
        # === 1. Loading point cloud ===
        print("Loading point cloud...")
        pcd = o3d.io.read_point_cloud(input_file)
        print(f"Loaded {len(pcd.points)} points")
        
        # === 2. Noise removal ===
        print("Removing outliers...")
        pcd, ind = pcd.remove_statistical_outlier(nb_neighbors=50, std_ratio=1.5)
        print(f"Remaining {len(pcd.points)} points after cleaning")
        
        # === 3. (Optional) very light downsample ===
        print("Light downsampling...")
        pcd = pcd.voxel_down_sample(voxel_size=0.002)
        print(f"Remaining {len(pcd.points)} points after downsampling")
        
        # === 4. Alpha Shapes reconstruction ===
        print(f"Alpha Shapes mesh reconstruction (alpha={alpha})...")
        mesh = o3d.geometry.TriangleMesh.create_from_point_cloud_alpha_shape(pcd, alpha)
        print(f"Created mesh with {len(mesh.vertices)} vertices and {len(mesh.triangles)} triangles")
        
        # === 5. Compute vertex normals ===
        print("Computing vertex normals...")
        mesh.compute_vertex_normals()
        print("Normals computed")
        
        # === 6. Mesh cleanup ===
        print("Cleaning mesh...")
        mesh.remove_unreferenced_vertices()
        mesh.remove_degenerate_triangles()
        mesh.remove_duplicated_triangles()
        mesh.remove_duplicated_vertices()
        mesh.remove_non_manifold_edges()
        print(f"Final mesh: {len(mesh.vertices)} vertices, {len(mesh.triangles)} triangles")
        
        # === 7. Saving results ===
        print(f"Saving mesh to {output_file}...")
        success = o3d.io.write_triangle_mesh(output_file, mesh)
        
        if success:
            print(f"Mesh successfully saved to {output_file}")
            return True
        else:
            print("Error saving mesh!")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    """Main function"""
    
    # Start timer
    start_time = time.time()
    
    # Check command line arguments
    if len(sys.argv) < 2:
        print("Point Cloud to Mesh Converter (Alpha Shapes)")
        print("=" * 50)
        print("Missing file argument!")
        print(f"\nUsage: python {sys.argv[0]} <input.ply|pcd> [output.ply] [alpha]")
        print("\nExamples:")
        print(f"  python {sys.argv[0]} snapshot.ply")
        print(f"  python {sys.argv[0]} snapshot.pcd custom_mesh.ply")
        print(f"  python {sys.argv[0]} snapshot.ply mesh.ply 0.05")
        print("\nAlpha parameter:")
        print("  - Smaller alpha (e.g., 0.01) = more detailed, tighter fit")
        print("  - Larger alpha (e.g., 0.1) = smoother, fills holes")
        print("  - Default: 0.03")
        
        # Show available point cloud files
        pc_files = [f for f in os.listdir('.') if f.endswith(('.ply', '.pcd'))]
        if pc_files:
            print(f"\nAvailable point cloud files in directory:")
            for pc_file in sorted(pc_files):
                print(f"  - {pc_file}")
        
        return
    
    # Get arguments
    input_file = sys.argv[1]
    
    # Output file (optional)
    output_file = "mesh_output.ply"
    if len(sys.argv) >= 3 and not sys.argv[2].replace('.', '').isdigit():
        output_file = sys.argv[2]
        if not output_file.endswith('.ply'):
            output_file += '.ply'
    
    # Alpha parameter (optional)
    alpha = 0.03  # default value
    if len(sys.argv) >= 3 and sys.argv[2].replace('.', '').replace('-', '').isdigit():
        try:
            alpha = float(sys.argv[2])
        except ValueError:
            print(f"Warning: Invalid alpha value '{sys.argv[2]}', using default 0.03")
    elif len(sys.argv) >= 4:
        try:
            alpha = float(sys.argv[3])
        except ValueError:
            print(f"Warning: Invalid alpha value '{sys.argv[3]}', using default 0.03")
    
    # Create mesh
    success = create_mesh_from_pointcloud(input_file, output_file, alpha)
    
    # Calculate execution time
    end_time = time.time()
    execution_time = end_time - start_time
    
    if success:
        print(f"\nFINISHED! Mesh has been saved as {output_file}")
        print("You can open it in MeshLab or another 3D viewer")
        print("\nTip: If the mesh looks too detailed or has holes,")
        print("     try adjusting the alpha parameter:")
        print("     - Increase alpha for smoother mesh (e.g., 0.05-0.1)")
        print("     - Decrease alpha for more details (e.g., 0.01-0.02)")
    
    # Print execution time
    minutes = int(execution_time // 60)
    seconds = execution_time % 60
    
    if minutes > 0:
        print(f"\nExecution time: {minutes} min {seconds:.2f} sec (total: {execution_time:.2f} sec)")
    else:
        print(f"\nExecution time: {execution_time:.2f} seconds")

if __name__ == "__main__":
    main()