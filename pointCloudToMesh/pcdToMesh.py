#!/usr/bin/env python3
import open3d as o3d
import numpy as np
import sys
import os
import time

def create_mesh_from_pointcloud(pcd_file, output_file="mesh_output.ply"):
    """Create mesh from point cloud PCD file"""
    
    if not os.path.exists(pcd_file):
        print(f"File {pcd_file} does not exist!")
        return False
    
    print(f"Processing {pcd_file}...")
    
    try:
        # === 1. Loading point cloud ===
        print("Loading point cloud...")
        pcd = o3d.io.read_point_cloud(pcd_file)
        print(f"Loaded {len(pcd.points)} points")
        
        # === 2. Noise removal ===
        print("Removing outliers...")
        pcd, ind = pcd.remove_statistical_outlier(nb_neighbors=50, std_ratio=1.5)
        print(f"Remaining {len(pcd.points)} points after cleaning")
        
        # === 3. (Optional) very light downsample ===
        print("Light downsampling...")
        pcd = pcd.voxel_down_sample(voxel_size=0.002)
        print(f"Remaining {len(pcd.points)} points after downsampling")
        
        # === 4. Normal estimation ===
        print("Estimating normals...")
        pcd.estimate_normals(search_param=o3d.geometry.KDTreeSearchParamHybrid(
            radius=0.1, max_nn=50))
        print("Normals estimated")
        
        # === 5. Poisson reconstruction ===
        print("Poisson mesh reconstruction...")
        mesh, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(
            pcd, depth=11)
        print(f"Created mesh with {len(mesh.vertices)} vertices and {len(mesh.triangles)} triangles")
        
        # === 6. Filtering low-density vertices ===
        print("Filtering low-density vertices...")
        densities = np.asarray(densities)
        cutoff = np.quantile(densities, 0.10)
        vertices_to_remove = densities < cutoff
        mesh.remove_vertices_by_mask(vertices_to_remove)
        print(f"Remaining {len(mesh.vertices)} vertices after filtering")
        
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

def main():
    """Main function"""
    
    # Start timer
    start_time = time.time()
    
    # Check command line arguments
    if len(sys.argv) < 2:
        print("Point Cloud (PCD) to Mesh Converter")
        print("=" * 40)
        print("Missing PCD file argument!")
        print(f"\nUsage: python {sys.argv[0]} <input.pcd> [output.ply]")
        print("\nExamples:")
        print(f"  python {sys.argv[0]} snapshot.pcd")
        print(f"  python {sys.argv[0]} snapshot.pcd custom_mesh.ply")
        
        # Show available PCD files
        pcd_files = [f for f in os.listdir('.') if f.endswith('.pcd')]
        if pcd_files:
            print(f"\nAvailable PCD files in directory:")
            for pcd_file in sorted(pcd_files):
                print(f"  - {pcd_file}")
        
        return
    
    # Get arguments
    input_file = sys.argv[1]
    
    # Output file (optional)
    output_file = "mesh_output.ply"
    if len(sys.argv) >= 3:
        output_file = sys.argv[2]
        if not output_file.endswith('.ply'):
            output_file += '.ply'
    
    # Create mesh
    success = create_mesh_from_pointcloud(input_file, output_file)
    
    # Calculate execution time
    end_time = time.time()
    execution_time = end_time - start_time
    
    if success:
        print(f"\nFINISHED! Mesh has been saved as {output_file}")
        print("You can open it in MeshLab or another 3D viewer")
    
    # Print execution time
    minutes = int(execution_time // 60)
    seconds = execution_time % 60
    
    if minutes > 0:
        print(f"\nExecution time: {minutes} min {seconds:.2f} sec (total: {execution_time:.2f} sec)")
    else:
        print(f"\nExecution time: {execution_time:.2f} seconds")

if __name__ == "__main__":
    main()