#!/usr/bin/env python3
import open3d as o3d
import numpy as np
import sys
import os
import time

def create_mesh_from_pointcloud(input_file, output_file="mesh_output.ply", radii=None):
    """Create mesh from point cloud using Ball Pivoting Algorithm (BPA)"""
    
    if not os.path.exists(input_file):
        print(f"File {input_file} does not exist!")
        return False
    
    # Default radii if not specified
    if radii is None:
        radii = [0.005, 0.01, 0.02, 0.04]
    
    print(f"Processing {input_file}...")
    print(f"Using Ball Pivoting Algorithm with radii: {radii}")
    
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
        
        # === 4. Normal estimation (REQUIRED for Ball Pivoting!) ===
        print("Estimating normals (required for Ball Pivoting)...")
        pcd.estimate_normals(search_param=o3d.geometry.KDTreeSearchParamHybrid(
            radius=0.1, max_nn=50))
        
        # Orient normals consistently
        print("Orienting normals consistently...")
        pcd.orient_normals_consistent_tangent_plane(100)
        print("Normals estimated and oriented")
        
        # === 5. Ball Pivoting reconstruction ===
        print(f"Ball Pivoting mesh reconstruction...")
        print(f"Trying radii: {radii}")
        mesh = o3d.geometry.TriangleMesh.create_from_point_cloud_ball_pivoting(
            pcd, o3d.utility.DoubleVector(radii))
        print(f"Created mesh with {len(mesh.vertices)} vertices and {len(mesh.triangles)} triangles")
        
        # === 6. Compute vertex normals ===
        print("Computing vertex normals...")
        mesh.compute_vertex_normals()
        print("Normals computed")
        
        # === 7. Mesh cleanup ===
        print("Cleaning mesh...")
        mesh.remove_unreferenced_vertices()
        mesh.remove_degenerate_triangles()
        mesh.remove_duplicated_triangles()
        mesh.remove_duplicated_vertices()
        mesh.remove_non_manifold_edges()
        print(f"Final mesh: {len(mesh.vertices)} vertices, {len(mesh.triangles)} triangles")
        
        # === 8. Saving results ===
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

def parse_radii(radii_str):
    """Parse radii from command line string"""
    try:
        # Split by comma and convert to floats
        radii = [float(r.strip()) for r in radii_str.split(',')]
        return radii
    except:
        print(f"Warning: Invalid radii format '{radii_str}'")
        return None

def main():
    """Main function"""
    
    # Start timer
    start_time = time.time()
    
    # Check command line arguments
    if len(sys.argv) < 2:
        print("Point Cloud to Mesh Converter (Ball Pivoting)")
        print("=" * 55)
        print("Missing file argument!")
        print(f"\nUsage: python {sys.argv[0]} <input.ply|pcd> [output.ply] [radii]")
        print("\nExamples:")
        print(f"  python {sys.argv[0]} snapshot.ply")
        print(f"  python {sys.argv[0]} snapshot.pcd custom_mesh.ply")
        print(f"  python {sys.argv[0]} snapshot.ply mesh.ply 0.005,0.01,0.02")
        print("\nRadii parameter:")
        print("  - List of ball radii (comma-separated)")
        print("  - Smaller radii catch fine details")
        print("  - Larger radii fill bigger gaps")
        print("  - Default: 0.005,0.01,0.02,0.04")
        print("  - Tip: Use multiple radii for best results!")
        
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
    radii = None
    
    if len(sys.argv) >= 3:
        # Check if second argument is radii or output file
        if ',' in sys.argv[2] or (sys.argv[2].replace('.', '').replace('-', '').isdigit() and '.' in sys.argv[2]):
            # It's radii
            radii = parse_radii(sys.argv[2])
        else:
            # It's output file
            output_file = sys.argv[2]
            if not output_file.endswith('.ply'):
                output_file += '.ply'
    
    if len(sys.argv) >= 4:
        # Third argument should be radii
        radii = parse_radii(sys.argv[3])
    
    # Create mesh
    success = create_mesh_from_pointcloud(input_file, output_file, radii)
    
    # Calculate execution time
    end_time = time.time()
    execution_time = end_time - start_time
    
    if success:
        print(f"\nFINISHED! Mesh has been saved as {output_file}")
        print("You can open it in MeshLab or another 3D viewer")
        print("\nTip: If the mesh has holes or missing triangles,")
        print("     try adjusting the radii:")
        print("     - Add larger radii to fill bigger gaps (e.g., 0.08, 0.1)")
        print("     - Add smaller radii for finer details (e.g., 0.001, 0.002)")
        print("     - Use 3-5 different radii for best coverage")
    
    # Print execution time
    minutes = int(execution_time // 60)
    seconds = execution_time % 60
    
    if minutes > 0:
        print(f"\nExecution time: {minutes} min {seconds:.2f} sec (total: {execution_time:.2f} sec)")
    else:
        print(f"\nExecution time: {execution_time:.2f} seconds")

if __name__ == "__main__":
    main()